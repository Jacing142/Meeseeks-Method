"""Cross-batch agreement pool for one arm in one learning replication.

Proposals persist across groups. Matching is exact first (Run 1's change key on stable paragraph ids), then a
semantic judge on prefiltered pairs. One vote per episode (duplicates refused). A proposal stays valid only
while every paragraph it targets (and an ADD's anchor) is unchanged on the current head; otherwise it is
invalidated and the invalidation is recorded. The judge only decides agreement; it never writes an edit.

The pool state is a pure fold over its event log, so an interrupted run rebuilds it exactly from the store.
"""
import copy
import re
from .common import digest, r1doc

OPEN = "pending"
CLOSED = ("published", "rejected", "rejected_safety", "rejected_over_cap", "retired")
MAX_EVALUATIONS = 2


def gates_in(text, gate_names):
    return {g for g in gate_names if re.search(rf"\b{re.escape(g)}\b", text or "")}


def make_proposal(result, doc, version, seq, meta):
    """A pool proposal from one episode's valid, non-NOTHING contribution, or None."""
    rec = result.get("contribution")
    if not rec or not rec["valid"] or rec["contribution"]["operation"] == "NOTHING":
        return None
    c = rec["contribution"]
    op = c["operation"]
    target_ids = [doc[x - 1]["id"] for x in c["targets"]]
    anchor = None
    if op == "ADD":
        a = len(doc) if c.get("after") is None else c["after"]
        anchor = "start" if a == 0 else ("end" if c.get("after") is None else doc[a - 1]["id"])
    return {"id": result["agent"], "seq": seq, "task": result["task"], "outcome": result["outcome"],
            "base_version": version, "contribution": c, "operation": op, "target_ids": target_ids,
            "target_digests": {doc[x - 1]["id"]: digest(doc[x - 1]["text"]) for x in c["targets"]},
            "target_texts": [doc[x - 1]["text"] for x in c["targets"]], "anchor": anchor,
            "key": list(map(lambda v: list(v) if isinstance(v, tuple) else v, r1doc.change_key(doc, c))),
            "described": r1doc.describe(doc, c), **meta}


def valid_on(prop, head):
    ids = {p["id"]: p for p in head}
    for tid in prop["target_ids"]:
        if tid not in ids or digest(ids[tid]["text"]) != prop["target_digests"][tid]:
            return False
    return prop["anchor"] in (None, "start", "end") or prop["anchor"] in ids


def retarget(prop, head):
    """The proposal's contribution expressed against the current head's paragraph numbers."""
    pos = {p["id"]: i + 1 for i, p in enumerate(head)}
    c = copy.deepcopy(prop["contribution"])
    c["targets"] = [pos[t] for t in prop["target_ids"]]
    if prop["operation"] == "ADD":
        c["after"] = 0 if prop["anchor"] == "start" else (None if prop["anchor"] == "end" else pos[prop["anchor"]])
    return c


class Pool:
    def __init__(self, arm, threshold, gate_names=(), judge_cap=24):
        self.arm, self.threshold, self.gate_names, self.judge_cap = arm, threshold, tuple(gate_names), judge_cap
        self.clusters, self.props, self.invalid = [], {}, set()

    # ------------------------------------------------------------ state from events
    @classmethod
    def replay(cls, arm, threshold, gate_names, events):
        p = cls(arm, threshold, gate_names)
        for e in events:
            p._apply(e)
        return p

    def _apply(self, e):
        kind = e["event"]
        if kind == "proposal":
            self.props[e["proposal"]["id"]] = e["proposal"]
        elif kind == "new_cluster":
            self.clusters.append({"id": e["cluster"], "members": [e["proposal"]], "how": ["first"], "status": OPEN,
                                  "evaluations": 0})
        elif kind == "join":
            c = self.cluster(e["cluster"])
            c["members"].append(e["proposal"])
            c["how"].append(e["how"])
        elif kind == "invalidate":
            self.invalid.add(e["proposal"])
        elif kind == "evaluated":
            c = self.cluster(e["cluster"])
            if e["result"] == "unresolved":
                c["evaluations"] += 1
                c["status"] = "retired" if c["evaluations"] >= MAX_EVALUATIONS else OPEN
            else:
                c["evaluations"] += 1
                c["status"] = e["result"]

    def cluster(self, cid):
        return next(c for c in self.clusters if c["id"] == cid)

    def valid_members(self, c):
        return [m for m in c["members"] if m not in self.invalid]

    # ------------------------------------------------------------ operations (each returns new events)
    def add(self, prop, judge_fn):
        """Place one proposal. judge_fn(desc_a, desc_b) -> (same, record). Returns (events, judgement records)."""
        if prop["id"] in self.props:
            return [{"event": "duplicate_refused", "proposal": prop["id"]}], []
        events, judgements = [], []
        e = {"event": "proposal", "proposal": prop}
        self._apply(e)
        events.append(e)
        calls = 0
        for c in [c for c in self.clusters if c["status"] == OPEN and self.valid_members(c)]:
            rep = self.props[self.valid_members(c)[0]]
            if rep["key"] == prop["key"]:
                how = "exact"
            elif self._comparable(rep, prop) and calls < self.judge_cap:
                calls += 1
                same, rec = judge_fn(rep["described"], prop["described"])
                judgements.append({**rec, "proposals": [rep["id"], prop["id"]], "cluster": c["id"]})
                if not same:
                    continue
                how = "judge"
            else:
                continue
            e = {"event": "join", "cluster": c["id"], "proposal": prop["id"], "how": how}
            self._apply(e)
            return events + [e], judgements
        e = {"event": "new_cluster", "cluster": f"{self.arm}-c{len(self.clusters) + 1:03d}", "proposal": prop["id"]}
        self._apply(e)
        return events + [e], judgements

    def _comparable(self, a, b):
        if set(a["target_ids"]) & set(b["target_ids"]):
            return True
        if a["operation"] == "ADD" and b["operation"] == "ADD":
            return True
        if "ADD" in (a["operation"], b["operation"]) or "MERGE" in (a["operation"], b["operation"]):
            ga = gates_in(a["contribution"]["text"] + " ".join(a["target_texts"]), self.gate_names)
            gb = gates_in(b["contribution"]["text"] + " ".join(b["target_texts"]), self.gate_names)
            return bool(ga & gb)
        return False

    def refresh(self, head, reason="target changed on the current head"):
        """Invalidate proposals whose targets or anchor no longer match the head. Returns events."""
        events = []
        for c in self.clusters:
            if c["status"] != OPEN:
                continue
            for m in self.valid_members(c):
                if not valid_on(self.props[m], head):
                    e = {"event": "invalidate", "proposal": m, "cluster": c["id"], "reason": reason}
                    self._apply(e)
                    events.append(e)
        return events

    def support(self, c):
        return len(self.valid_members(c))

    def candidate(self, head):
        """The deterministic choice for one evaluation opportunity, or None.
        Order: support (desc), never evaluated before evaluated, earliest first support, smaller resulting doc."""
        options = []
        for c in self.clusters:
            if c["status"] != OPEN or self.support(c) < self.threshold:
                continue
            reps = []
            for m in self.valid_members(c):
                p = self.props[m]
                try:
                    new = r1doc.apply(head, retarget(p, head))
                except r1doc.InvalidContribution:
                    continue
                reps.append((r1doc.size(new), p["seq"], p, new))
            if not reps:
                continue
            size, _, rep, new = min(reps, key=lambda x: (x[0], x[1]))
            first = min(self.props[m]["seq"] for m in self.valid_members(c))
            options.append(((-self.support(c), c["evaluations"], first, size), c, rep, new, size))
        if not options:
            return None
        _, c, rep, new, size = min(options, key=lambda x: x[0])
        return {"cluster": c["id"], "support": self.support(c), "members": self.valid_members(c), "how": c["how"],
                "evaluations": c["evaluations"], "representative": rep["id"], "contribution": retarget(rep, head),
                "doc": new, "tokens": size, "proposal": rep}

    def snapshot(self):
        return [{"cluster": c["id"], "status": c["status"], "support": self.support(c), "members": c["members"],
                 "invalid": [m for m in c["members"] if m in self.invalid], "how": c["how"],
                 "evaluations": c["evaluations"], "operation": self.props[c["members"][0]]["operation"]}
                for c in self.clusters]
