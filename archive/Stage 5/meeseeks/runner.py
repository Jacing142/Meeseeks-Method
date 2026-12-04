"""One scheduler for sealed task traces, role-matched reflections and frozen treatments."""
import json
import time
from .core import (BASE, CONTRACT, DRAFT, PLAN, SCHEDULE, S4, TASK, build_digest, canonical, data, digest, labels,
                   lineage, matches_schema, now, reflection_request, require, task_request, uid, verifier, visible)
from .policy import validate
from . import logic, tasksets

class Runner:
    def __init__(self,store,adapter,model=None,effort="low"):
        require(store.mode==adapter.mode,"transport provenance mismatch")
        self.s=store
        self.adapter=adapter
        self.model=model or ("scripted-v1" if store.mode=="scripted" else PLAN["api"]["primary_provisional"])
        self.effort=effort
        self.dataset=tasksets.selected(store)
        self.schedule=tasksets.schedule(self.dataset)
        self.base=tasksets.base(self.dataset)
        self.profile=digest([self.model,effort,PLAN,build_digest(),adapter.mode,self.dataset,logic.bank_digest() if self.dataset==logic.NAME else None])
        self.meta=tasksets.metadata(self.dataset)
        self._banks={}
        self._labels={}

    def cases(self,part):
        if part not in self._banks:
            self._banks[part]=tasksets.cases(self.dataset,part)
        return self._banks[part]

    def observe(self,part,cid,packet,answer,status):
        if part not in self._labels:
            self._labels[part]=tasksets.labels(self.dataset,part)
        scorer=logic.score if self.dataset==logic.NAME else verifier.score
        return scorer(answer,packet,self._labels[part][cid],status)

    def ask(self,req,slot,phase):
        key=digest([self.profile,slot])
        prior=self.s.optional("attempt",key)
        if prior:
            require(prior["request_digest"]==digest(req),"slot already bound to another request")
            return prior
        if self.s.mode=="live":
            attempts=[a for a in self.s.rows("attempt") if a["phase"]==phase and a["request"]["model"]==self.model]
            statuses={t["attempt"]:t["status"] for t in self.s.rows("trace")}
            statuses.update({p["attempt"]:p["status"] for p in self.s.rows("submission")})
            failures=[statuses.get(a["id"],a["status"])!="completed" for a in attempts]
            require(not (len(failures)>=3 and all(failures[-3:])) and not (len(failures)>=10 and sum(failures)/len(failures)>.2),
                    "technical-failure threshold; stop and review this block")
        started=now()
        t=time.monotonic()
        result=self.adapter.call(req,key,phase)
        if self.s.mode=="live" and result["status"]=="unknown_billing":
            self.s.put("transport_loss",str(result["billing_id"]),{"slot":key,"phase":phase,"result":result,"at":now()})
            raise ValueError("Ambiguous provider call. Reservation retained. Inspect budget and reconcile before resuming.")
        return self.s.put("attempt",key,dict(result,id=key,phase=phase,slot=slot,request=req,request_digest=digest(req),
                          started=started,elapsed=time.monotonic()-t,mode=self.s.mode))

    def task(self,part,cid,version,phase,slot,joint=False):
        require(digest(version["rules"])==version["digest"],"pinned definition digest mismatch")
        if self.dataset==logic.NAME:
            parts={"pretest_task":{"pretest"},"source":{"learning"},"combined":{"learning"},
                   "trial":{"development","regression"},"baseline":{"development","regression"},
                   "recheck":{"development","regression"},"inheritance":{"fresh"},"holdout":{"holdout"},
                   "repair_source":{"learning"},"repair_followup":{"fresh"},"restore_check":{"learning"},
                   "probe":{"learning"},"shift":{"shift"}}
            require(part in parts.get(phase,set()),"phase and partition disagree")
        key=digest([self.profile,slot,"trace"])
        prior=self.s.optional("trace",key)
        if prior:
            require((prior["version"],prior["case"])==(version["id"],cid),"trace binding differs")
            return prior
        packet=self.cases(part)[cid]["packet"]
        req=task_request(self.model,packet,version["rules"],joint,self.effort)
        a=self.ask(req,slot,phase)
        answer=None
        obj=None
        status=a["status"]
        if status=="completed":
            try:
                obj=verifier.strict_loads(a["raw"])
                if joint:
                    require(isinstance(obj,dict) and set(obj)=={"answer","contribution"},"combined envelope")
                answer=obj["answer"] if joint else obj
                schema, valid = (logic.SCHEMA,logic.valid_answer) if self.dataset==logic.NAME else (TASK,verifier.valid_answer)
                require(matches_schema(answer,schema) and valid(answer,packet),"task answer")
            except (ValueError,TypeError,KeyError,RecursionError):
                status="schema_invalid"
        result=self.observe(part,cid,packet,answer,status)
        cutoff=now()
        loaded=visible(version["rules"],packet)
        view={"packet":packet,"procedures":loaded,"task_contract":logic.CONTRACT if self.dataset==logic.NAME else CONTRACT,"answer":answer,
              "terminal":status,"feedback":{"passed":result["passed"],"codes":result["codes"]}}
        if status!="completed":
            view["visible_output"]=a["raw"][:4000]
        trace={"id":key,"actor":uid(),"case":cid,"part":part,"family":self.meta[cid]["family"],
               "line":version["line"],"version":version["id"],"generation":version["generation"],
               "snapshot":version["digest"],"phase":phase,"profile":self.profile,"model":self.model,"mode":self.s.mode,
               "attempt":a["id"],"status":status,"result":result,"view":view,"view_digest":digest(view),
               "cutoff":cutoff,"loaded_ids":[r["id"] for r in loaded],"rule_bytes":len(canonical(loaded).encode()),
               "input_estimate":(len(canonical(req).encode())+3)//4}
        if self.dataset==logic.NAME:
            ref = self._labels[part][cid]["expected"]
            trace.update(dataset=self.dataset, difficulty=self.meta[cid]["difficulty"],
                         complexity=self.meta[cid]["complexity"], truth_category=ref["status"])
        if self.s.mode=="live":
            from .pilot import tokenizer
            trace["rule_tokens"]=len(tokenizer().encode(canonical(loaded)))
        with self.s.atomic():
            self.s.put("trace",key,trace)
            if joint:
                self.submit(trace,version,"combined","joint",obj.get("contribution") if isinstance(obj,dict) else None,
                            a["id"],a["status"] if isinstance(obj,dict) and set(obj)=={"answer","contribution"} else status,pre_feedback=True)
        return trace

    def submit(self,tr,ver,role,wording,draft,attempt,status,pre_feedback=False):
        require(tr["part"] in ("pretest","learning"),"partition closed to contributions")
        key=digest([tr["id"],role])
        patch=None
        reason=""
        if status=="completed":
            try:
                patch=validate(draft,ver["rules"],tr["view"]["packet"],None if pre_feedback else tr["view"]["feedback"])
            except (ValueError,KeyError,TypeError,RecursionError) as exc:
                status="policy_invalid" if matches_schema(draft,DRAFT) else "schema_invalid"
                reason=str(exc)
        patch_id=digest([ver["id"],patch]) if patch else None
        if patch and not self.s.optional("candidate",patch_id):
            self.s.put("candidate",patch_id,{"id":patch_id,"base":ver["id"],"line":ver["line"],"patch":patch})
        return self.s.put("submission",key,{"id":key,"trace":tr["id"],"role":role,"wording":wording,
               "actor":tr["actor"] if role in ("executor","combined") else uid(),"mode":self.s.mode,
               "cutoff":None if pre_feedback else tr["cutoff"],"view_digest":None if pre_feedback else tr["view_digest"],
               "attempt":attempt,"raw_draft":draft,"status":status,"reason":reason,"candidate":patch_id})

    def reflect(self,tr,version,role,wording,phase="reflection"):
        require(tr["part"] in ("pretest","learning"),"partition closed to reflection")
        key=digest([tr["id"],role])
        if self.s.optional("submission",key):
            return self.s.get("submission",key)
        require(tr["version"]==version["id"] and digest(tr["view"])==tr["view_digest"],"trace seal")
        req=reflection_request(self.model,tr["view"],role,wording,self.effort)
        a=self.ask(req,"reflect/"+key,phase)
        draft=None
        status=a["status"]
        if status=="completed":
            try:
                draft=verifier.strict_loads(a["raw"])
            except (ValueError,RecursionError):
                status="schema_invalid"
        with self.s.atomic():
            return self.submit(tr,version,role,wording,draft,a["id"],status)

    def pilot(self,route="luna"):
        require(route in ("luna","mini"),"route")
        ver=self.s.seed("M",self.base)
        require(ver["generation"]==0,"source block requires frozen V0")
        rows=[r for r in self.schedule["source_schedule"] if route=="luna" or r["mini_h1"]]
        block={"route":route,"profile":self.profile,"version":ver["id"],"scheduled":[r["case_id"] for r in rows]}
        if not self.s.optional("block","H1"):
            self.s.put("block","H1",block)
        require(self.s.get("block","H1")==block,"frozen H1 block")
        smoke=self.schedule["first_combined_case_id"]
        self.task("learning",smoke,ver,"combined","joint/"+smoke,True)
        for row in rows:
            cid=row["case_id"]
            joint=row[route+"_combined"]
            first=row["combined_first_"+route]
            if joint and first:
                self.task("learning",cid,ver,"combined","joint/"+cid,True)
            tr=self.task("learning",cid,ver,"source","source/"+cid)
            if joint and not first:
                self.task("learning",cid,ver,"combined","joint/"+cid,True)
            order=("executor","reviewer") if row["reflection_first"]=="H1-A" else ("reviewer","executor")
            for role in order:
                self.reflect(tr,ver,role,row["wording"])
        return len(rows)

    def inheritance(self):
        m=self.s.head("M")
        static=self.s.seed("S0",self.base)
        require(m and m["generation"]>0,"no approved release")
        for i,cid in enumerate(self.schedule["inheritance_cases"]):
            for v in ([static,m] if i%2==0 else [m,static]):
                self.task("fresh" if self.dataset==logic.NAME else "learning",cid,v,"inheritance","inherit/"+v["id"]+"/"+cid)

    def pretest(self):
        v=self.s.seed("qualification",self.base)
        for i,cid in enumerate(self.cases("pretest")):
            tr=self.task("pretest",cid,v,"pretest_task","pretest/"+cid)
            self.reflect(tr,v,"executor","w1" if i%2==0 else "w2","pretest_reflection")

def parity(packet, rules, model):
    # Logical actor identity is application-side metadata; both render from a fresh copy.
    temporary=task_request(model,packet,rules)
    persistent=task_request(model,json.loads(canonical(packet)),json.loads(canonical(rules)))
    require(temporary==persistent,"P0 context mismatch")
    return digest(temporary)
