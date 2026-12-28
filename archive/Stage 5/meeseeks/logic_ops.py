"""Offline integrity, private terminal draw and committed dataset registration."""
import json
import secrets
from pathlib import Path
from . import logic
from .core import ROOT, canonical, digest, read, require

MANIFEST = ROOT / "config/logic_integrity.json"


def public_manifest():
    return {"version":logic.CONFIG["version"],"configuration":digest(logic.CONFIG),
            "partitions":{p:{"count":len(b),"sha256":digest(b)} for p,b in logic.corpus().items()},
            "public_sha256":logic.bank_digest(),"terminal_count":len(logic.CONFIG["partitions"]["holdout"])}


def check():
    manifest = public_manifest()
    require(manifest == read(MANIFEST),"public bank differs from frozen manifest")
    return {"verified":logic.verify(logic.corpus()), **manifest}


def create_vault(directory):
    directory = Path(directory).resolve()
    require(not directory.is_relative_to(ROOT.parent),"place the custodian vault outside the checkout")
    check()
    # Build and verify in memory before exposing the receipt. Refuse to replace an existing draw.
    key = secrets.token_hex(32)
    rows = logic.terminal(key)
    logic.verify({"holdout":rows})
    receipt = digest(rows)
    directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    path = directory / "logic-key.json"
    with path.open("x",encoding="utf-8") as handle:
        json.dump({"key":key,"commitment":receipt,"public_sha256":logic.bank_digest()}, handle)
    return {"holdout_commitment":receipt, "count":len(rows)}


def terminal_banks(directory,commitment):
    info = read(Path(directory)/"logic-key.json")
    require(info["commitment"]==commitment and info["public_sha256"]==logic.bank_digest(),"wrong custody receipt")
    rows = logic.terminal(info["key"])
    require(digest(rows)==commitment,"terminal bank differs from preregistration")
    return ({k:{"case_id":k,"packet":v["packet"]} for k,v in rows.items()},
            {k:{"expected":v["expected"]} for k,v in rows.items()},
            {k:{f:v[f] for f in ("family","source_group","difficulty","complexity")} for k,v in rows.items()})


def export_public(directory, seed=None):
    """Export an operator-controlled development draw. Never generate the terminal partition."""
    directory = Path(directory)
    check()
    if seed is None:
        banks = logic.corpus()
    else:
        require(bool(seed.strip()),"empty replay seed")
        reserved = set()
        banks = {p:logic.generate_partition(p,seed,reserved) for p in logic.corpus()}
    verified = logic.verify(banks)
    directory.mkdir(parents=True,exist_ok=False)
    for side in ("inputs","evaluator"):
        (directory/side).mkdir()
    for part,rows in banks.items():
        with (directory/"inputs"/(part+".jsonl")).open("x",encoding="utf-8") as inp, (
                directory/"evaluator"/(part+".jsonl")).open("x",encoding="utf-8") as ref:
            for cid,row in rows.items():
                inp.write(canonical({"case_id":cid,"packet":row["packet"]})+"\n")
                ref.write(canonical({k:v for k,v in row.items() if k!="packet"})+"\n")
    manifest={"generator":logic.CONFIG["version"],"seed":seed if seed is not None else logic.CONFIG["seed"],
              "bank_sha256":digest(banks),"verified":verified,"registered_pilot":digest(banks)==logic.bank_digest()}
    (directory/"manifest.json").write_text(canonical(manifest)+"\n",encoding="utf-8")
    return manifest
