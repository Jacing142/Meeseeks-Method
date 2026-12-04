"""Manual packet transfer; no provider calls. Adjudications never mutate frozen references."""
import json
from pathlib import Path
from .core import CONTRACT, ROOT, TASK, canonical, data, digest, labels, read, require, verifier, matches_schema

def schema():
    item={"type":"object","properties":{"case_id":{"type":"string"},"answer":TASK,
          "evidence_ids":{"type":"array","items":{"type":"string"}},"rationale":{"type":"string"},
          "ambiguity":{"type":["string","null"]}}}
    item.update(required=list(item["properties"]),additionalProperties=False)
    return {"type":"object","properties":{"package":{"type":"string"},"source":{"type":"string"},
            "reviews":{"type":"array","items":item}},"required":["package","source","reviews"],"additionalProperties":False}

def package(part,records):
    aliases={digest(["label-review-v1",part,cid])[:18]:cid for cid in records}
    body=[{"case_id":a,"packet":records[cid]["packet"]} for a,cid in sorted(aliases.items())]
    return {"package":digest([CONTRACT,body]),"cases":body},aliases

def export(part,out,records=None):
    payload,_=package(part,data(part) if records is None else records)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False)
    for name,obj in [("cases.json",payload),("response.schema.json",schema())]:
        (out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    (out/"contract.md").write_text(CONTRACT,encoding="utf-8")
    (out/"review_prompt.md").write_bytes((ROOT/"review_packages/REVIEW_PROMPT.md").read_bytes())
    return payload["package"]

def import_review(s,part,path,source_kind="AI-assisted",records=None,references=None):
    require(source_kind in ("AI-assisted","independent human"),"label provenance")
    records=data(part) if records is None else records
    refs=labels(part) if references is None else references
    pkg,aliases=package(part,records)
    raw=Path(path).read_text(encoding="utf-8").strip()
    if raw.startswith("```json\n") and raw.endswith("\n```"):
        raw=raw[8:-4]
    obj=verifier.strict_loads(raw)
    require(matches_schema(obj,schema()) and obj["package"]==pkg["package"] and obj["source"].strip(),"invalid review package, source or schema")
    ids=[r["case_id"] for r in obj["reviews"]]
    require(len(ids)==len(set(ids)) and set(ids)<=set(aliases),"duplicate or unknown case")
    results=[]
    for row in obj["reviews"]:
        cid=aliases[row["case_id"]]
        packet=records[cid]["packet"]
        require(verifier.valid_answer(row["answer"],packet) and row["evidence_ids"] and
                set(row["evidence_ids"])<={m["id"] for m in packet["messages"]} and row["rationale"].strip(),"invalid answer or unsupported evidence")
        reasons=[]
        if row["answer"]!=refs[cid]["expected"]:
            reasons.append("answer differs")
        if row["ambiguity"]:
            reasons.append("material ambiguity")
        if set(row["evidence_ids"]).isdisjoint(refs[cid]["evidence_ids"]):
            reasons.append("disjoint evidence")
        results.append({"case":cid,"review":row,"reference":refs[cid]["expected"],"reasons":reasons})
    for alias in set(aliases)-set(ids):
        results.append({"case":aliases[alias],"reasons":["missing review"]})
    key=digest([part,source_kind,obj])
    record={"id":key,"part":part,"package":pkg["package"],"source":obj["source"],"kind":source_kind,
            "results":results,"reference_source":"Stage 4 original single-author annotation"}
    if not s.optional("label_review",key):
        s.put("label_review",key,record)
    return {"id":key,"assigned":len(records),"returned":len(ids),"queue":[r for r in results if r["reasons"]]}

def adjudicate(s,review_id,cid,ruling,reason):
    review=s.get("label_review",review_id)
    require(any(r["case"]==cid and r["reasons"] for r in review["results"]) and reason.strip(),"no outstanding issue")
    require(ruling in {"retain","amend-next-block","defer"},"unknown ruling")
    from .governance import operator
    key=digest([review_id,cid])
    return s.put("adjudication",key,{"id":key,"review":review_id,"case":cid,"ruling":ruling,"reason":reason,
                                    "by":operator(s,"adjudicate "+key[:12])})
