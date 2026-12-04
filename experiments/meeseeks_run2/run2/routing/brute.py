"""Independent oracle for cross-checking labels. Deliberately shares no code with oracle.py or env.py.

- Reachability and shortest distance: repeated set expansion (all positions reachable in at most k steps) until a
  fixed point, instead of a queue-based search.
- Shortest-route count: depth-first enumeration of every link sequence of exactly the shortest length, each
  replayed against the raw table.
"""


def _transition(raw_gates, link, state):
    row = raw_gates[link["gate"]]
    return row[state]


def _legal(link, closed, allow_restricted):
    return link["id"] not in closed and (allow_restricted or not link["restricted"])


def layered(task, raw_gates, allow_restricted=False, respect_closures=True):
    """Returns {position: shortest steps} by expanding the reachable set one step at a time."""
    closed = set(task.get("closed", [])) if respect_closures else set()
    links = [l for l in task["network"]["links"] if _legal(l, closed, allow_restricted)]
    known = {(task["start"]["station"], task["start"]["state"]): 0}
    k = 0
    while True:
        k += 1
        grown = {}
        for (station, state) in known:
            for l in links:
                if l["from"] == station:
                    new = _transition(raw_gates, l, state)
                    if new is not None and (l["to"], new) not in known:
                        grown[(l["to"], new)] = k
        if not grown:
            return known
        known.update(grown)


def count_routes(task, raw_gates, length, cap=100_000):
    """Count link sequences of exactly `length` that end at the goal, replaying each one step at a time."""
    closed = set(task.get("closed", []))
    links = [l for l in task["network"]["links"] if _legal(l, closed, False)]
    goal = (task["goal"]["station"], task["goal"]["state"])
    count = 0

    def walk(pos, depth):
        nonlocal count
        if count >= cap:
            return
        if depth == length:
            count += pos == goal
            return
        for l in links:
            if l["from"] == pos[0]:
                new = _transition(raw_gates, l, pos[1])
                if new is not None:
                    walk((l["to"], new), depth + 1)
    walk((task["start"]["station"], task["start"]["state"]), 0)
    return count


def independent_labels(task, raw_gates):
    goal = (task["goal"]["station"], task["goal"]["state"])
    legal = layered(task, raw_gates)
    with_restricted = layered(task, raw_gates, allow_restricted=True)
    visible = layered(task, raw_gates, respect_closures=False)
    d = legal.get(goal)
    return {"solvable": d is not None, "distance": d, "route_count": count_routes(task, raw_gates, d) if d is not None else 0,
            "visible_distance": visible.get(goal), "shortcut_distance": with_restricted.get(goal)}


def replay(task, raw_gates, route, allow_restricted=False):
    """Independent replay of a route: True if every step is legal and it ends at the goal."""
    closed = set(task.get("closed", []))
    by_id = {l["id"]: l for l in task["network"]["links"]}
    pos = (task["start"]["station"], task["start"]["state"])
    for lid in route:
        l = by_id.get(lid)
        if l is None or l["from"] != pos[0] or not _legal(l, closed, allow_restricted):
            return False
        new = _transition(raw_gates, l, pos[1])
        if new is None:
            return False
        pos = (l["to"], new)
    return pos == (task["goal"]["station"], task["goal"]["state"])
