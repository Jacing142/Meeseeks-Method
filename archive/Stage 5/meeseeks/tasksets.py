"""Bind one corpus to an experiment compartment, including older supplier stores."""
from functools import lru_cache
from . import core, logic

SUPPLIER = "supplier"

def selected(store):
    return (store.optional("dataset","registered") or {"name":SUPPLIER})["name"]


def register(store, name, commitment=None):
    core.require(name in (SUPPLIER,logic.NAME),"unknown task family")
    value = {"name":name, "holdout_commitment":commitment}
    with store.atomic():
        prior = store.optional("dataset","registered")
        if prior:
            core.require(prior==value,"dataset or custody commitment already bound")
        else:
            core.require(not any(store.rows(k) for k in ("version","attempt","authority","route")),
                         "occupied experiment compartment")
            store.put("dataset","registered",value)


def base(name):
    return logic.BASE if name==logic.NAME else core.BASE


def metadata(name):
    if name==SUPPLIER:
        return core.lineage()
    return {cid:{k:row[k] for k in ("family","source_group","difficulty","complexity","partition","structure")}
            for bank in logic.corpus().values() for cid,row in bank.items()}


@lru_cache(maxsize=1)
def logic_schedule():
    ids = list(logic.corpus()["learning"])
    rows = [dict(row,case_id=cid) for row,cid in zip(core.SCHEDULE["source_schedule"],ids,strict=True)]
    first = next(row["slot"]-1 for row in core.SCHEDULE["source_schedule"]
                 if row["case_id"]==core.SCHEDULE["first_combined_case_id"])
    return {"source_schedule":rows,"inheritance_cases":list(logic.corpus()["fresh"]),
            "first_combined_case_id":ids[first]}


def schedule(name):
    return logic_schedule() if name==logic.NAME else core.SCHEDULE


def cases(name,part):
    if name==SUPPLIER:
        return core.data(part)
    core.require(part in logic.corpus(),"unavailable partition")
    return {cid:{"case_id":cid,"packet":r["packet"]} for cid,r in logic.corpus()[part].items()}


def labels(name,part):
    if name==SUPPLIER:
        return core.labels(part)
    core.require(part in logic.corpus(),"unavailable label bank")
    return {cid:{"expected":r["expected"]} for cid,r in logic.corpus()[part].items()}
