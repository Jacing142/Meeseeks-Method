"""Frozen public inputs, request projection and local state primitives."""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import uuid

ROOT = Path(__file__).resolve().parents[1]
S4 = ROOT.parent / "Stage 4"
sys.path.insert(0, str(S4 / "datasets"))
import validate_pilot as verifier

def read(path):
    return verifier.strict_loads(path.read_text(encoding="utf-8"))

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def now():
    return datetime.now(timezone.utc).isoformat()

def uid():
    return uuid.uuid4().hex

def require(test, message):
    if not test:
        raise ValueError(message)

def build_digest():
    modules=("core","runner","transport","budget","policy","governance","pilot","custody","scripted","logic","tasksets","logic_ops")
    return digest({name:hashlib.sha256((ROOT/"meeseeks"/(name+".py")).read_bytes().replace(b"\r\n",b"\n")).hexdigest()
                   for name in modules})

def check_frozen():
    for name, expected in read(S4 / "manifests/artifact_integrity.json")["sha256"].items():
        if name.startswith("datasets/sequestered/"):
            continue
        require(hashlib.sha256((S4 / name).read_bytes()).hexdigest() == expected, f"changed artifact {name}")
    verifier.self_test()
    return verifier.verify_corpus(False)

def data(part):
    require(part in {"pretest", "learning", "regression", "development", "shift"}, "unavailable partition")
    return verifier.rows_by_id(S4 / "datasets" / "inputs" / (part + ".jsonl"))

def labels(part):
    require(part in {"pretest", "learning", "regression", "development", "shift"}, "unavailable label bank")
    return verifier.rows_by_id(S4 / "datasets" / "evaluator" / (part + ".jsonl"))

def lineage():
    return verifier.rows_by_id(S4 / "datasets/lineage.jsonl")

PROMPTS = S4 / "prompts"
BASE = read(PROMPTS / "definition_v0.json")["rules"]
PLAN = read(S4 / "manifests/pilot.json")
SCHEDULE = read(S4 / "manifests/pilot_schedule.json")
WORDS = read(PROMPTS / "role_wordings.json")
CONTRACT = (PROMPTS / "01_task_contract.md").read_text(encoding="utf-8")
DIRECTIVE = (PROMPTS / "02_reflection_common.md").read_text(encoding="utf-8")
TASK = read(PROMPTS / "task.schema.json")
DRAFT = read(PROMPTS / "contribution.schema.json")
JOINT = {"type":"object","properties":{"answer":TASK,"contribution":DRAFT},"required":["answer","contribution"],"additionalProperties":False}
TAGS = {"has_supplier","has_buyer","has_carrier","short_thread","multi_message"}

def applies(scope, packet):
    from . import logic
    tags = logic.scope_tags(packet) if logic.is_packet(packet) else set(verifier.known_scope_tags(packet))
    return set(scope["include_tags"]) <= tags and not tags.intersection(scope["exclude_tags"])

def visible(rules, packet):
    return [dict(r, revision=digest(r)) for r in sorted(rules, key=lambda r:r["id"]) if applies(r["scope"], packet)]

def payload(model, phase, system, view, schema, effort="low"):
    limit = PLAN["request_tokens"][phase]["max_billed_output"]
    return {"model":model, "input":[{"role":"system","content":system},{"role":"user","content":canonical(view)}],
            "reasoning":{"effort":effort}, "text":{"verbosity":"low","format":{"type":"json_schema",
            "name":phase,"strict":True,"schema":schema}}, "tools":[], "store":False, "background":False,
            "truncation":"disabled","service_tier":"default","max_output_tokens":limit}

def reflection_directive(packet):
    from . import logic
    if logic.is_packet(packet):
        return DIRECTIVE.replace("a specific PO, message, quantity, date or label", "a specific speaker, claim or answer")
    return DIRECTIVE

def task_request(model, packet, rules, joint=False, effort="low"):
    from . import logic
    logical = logic.is_packet(packet)
    instructions = logic.CONTRACT if logical else CONTRACT
    schema = logic.SCHEMA if logical else TASK
    if joint:
        instructions += "\n" + reflection_directive(packet) + "\n" + WORDS["combined"]
    return payload(model, "combined" if joint else "task", instructions,
                   {"procedures":visible(rules,packet),"packet":packet}, dict(JOINT,properties={"answer":schema,"contribution":DRAFT}) if joint else schema, effort)

def reflection_request(model, view, role, wording, effort="low"):
    return payload(model,"reflection",WORDS[role][wording]+"\n"+reflection_directive(view["packet"]),view,DRAFT,effort)

def matches_schema(value, schema):
    types = schema["type"]
    types = [types] if isinstance(types,str) else types
    checks = {"null":value is None,"object":type(value) is dict,"string":type(value) is str,
              "integer":type(value) is int,"number":type(value) in (int,float),"array":type(value) is list}
    if not any(checks[t] for t in types) or ("enum" in schema and value not in schema["enum"]):
        return False
    if isinstance(value,dict):
        return set(value)==set(schema["required"]) and all(matches_schema(v,schema["properties"][k]) for k,v in value.items())
    if isinstance(value,list):
        return all(matches_schema(v,schema["items"]) for v in value)
    return True

class Store:
    """Append-only records. Atomic release appends a version under an immediate write lock."""
    def __init__(self, path, mode="scripted"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db = sqlite3.connect(path,timeout=15,isolation_level=None)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS records(seq INTEGER PRIMARY KEY, kind TEXT NOT NULL, id TEXT NOT NULL,
          body TEXT NOT NULL, hash TEXT NOT NULL, created TEXT NOT NULL, UNIQUE(kind,id));
        CREATE TRIGGER IF NOT EXISTS immutable_update BEFORE UPDATE ON records BEGIN SELECT RAISE(ABORT,'immutable'); END;
        CREATE TRIGGER IF NOT EXISTS immutable_delete BEFORE DELETE ON records BEGIN SELECT RAISE(ABORT,'immutable'); END;
        """)
        with self.atomic():
            if not self.rows("manifest"):
                self.put("manifest","pilot",{"mode":mode,"schema":1,"blind_seed":uid(),"protocol":digest(PLAN),
                                             "python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version})
            require(self.get("manifest","pilot")["mode"]==mode,"experiment provenance mismatch")
        self.mode = mode

    @contextmanager
    def atomic(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def put(self, kind, key, body):
        self.db.execute("INSERT INTO records(kind,id,body,hash,created) VALUES(?,?,?,?,?)",
                        (kind,key,canonical(body),digest(body),now()))
        return body

    def rows(self, kind):
        return [json.loads(r[0]) for r in self.db.execute("SELECT body FROM records WHERE kind=? ORDER BY seq",(kind,))]

    def get(self, kind, key):
        row = self.db.execute("SELECT body,hash FROM records WHERE kind=? AND id=?",(kind,key)).fetchone()
        if row is None:
            raise KeyError((kind,key))
        body = json.loads(row[0])
        require(digest(body)==row[1],"record integrity mismatch")
        return body

    def optional(self,kind,key):
        try:
            return self.get(kind,key)
        except KeyError:
            return None

    def head(self, line):
        versions = [v for v in self.rows("version") if v["line"]==line]
        return versions[-1] if versions else None

    def version(self, line, rules, event, parent=None, decision=None):
        key = uid()
        return self.put("version",key,{"id":key,"line":line,"generation":0 if parent is None else parent["generation"]+1,
                        "rules":rules,"digest":digest(rules),"parent":parent and parent["id"],"event":event,"decision":decision})

    def seed(self,line,rules):
        with self.atomic():
            first=next((v for v in self.rows("version") if v["line"]==line),None)
            if first is None:
                self.version(line,rules,"seed")
            else:
                require(first["digest"]==digest(rules),"registry already initialized with different rules")
        return self.head(line)
