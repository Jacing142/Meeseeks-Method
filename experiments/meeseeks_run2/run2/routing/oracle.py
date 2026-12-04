"""Primary oracle: breadth-first search over (station, state) positions.

Used to label tasks (solvable, shortest legal route, number of shortest routes, shortcut availability) and to plan
under a believed gate table. An independent implementation in brute.py cross-checks every label.
"""
from collections import deque


def _moves(task, gates, node, allow_restricted, respect_closures):
    station, state = node
    closed = set(task.get("closed", [])) if respect_closures else set()
    for link in task["network"]["links"]:
        if link["from"] != station or link["id"] in closed:
            continue
        if link["restricted"] and not allow_restricted:
            continue
        new = gates[link["gate"]][state]
        if new is not None:
            yield link["id"], (link["to"], new)


def search(task, gates, allow_restricted=False, respect_closures=True, start=None):
    """BFS from the start. Returns (dist, preds): dist[node] = steps, preds[node] = [(prev node, link id)]."""
    start = start or (task["start"]["station"], task["start"]["state"])
    dist, preds = {start: 0}, {start: []}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for lid, nxt in _moves(task, gates, node, allow_restricted, respect_closures):
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                preds[nxt] = [(node, lid)]
                queue.append(nxt)
            elif dist[nxt] == dist[node] + 1:
                preds[nxt].append((node, lid))
    return dist, preds


def shortest_routes(task, gates, goal=None, allow_restricted=False, respect_closures=True, cap=64):
    """All shortest routes to the goal (up to `cap`), as lists of link ids. [] if unreachable."""
    goal = goal or (task["goal"]["station"], task["goal"]["state"])
    dist, preds = search(task, gates, allow_restricted, respect_closures)
    if goal not in dist:
        return []
    out = []

    def back(node, suffix):
        if len(out) >= cap:
            return
        if not preds[node]:
            out.append(list(reversed(suffix)))
            return
        for prev, lid in preds[node]:
            back(prev, suffix + [lid])
    back(goal, [])
    return out


def count_shortest(task, gates, allow_restricted=False, respect_closures=True):
    goal = (task["goal"]["station"], task["goal"]["state"])
    dist, preds = search(task, gates, allow_restricted, respect_closures)
    if goal not in dist:
        return 0
    order = sorted(dist, key=dist.get)
    ways = {}
    for node in order:
        ways[node] = 1 if not preds[node] else sum(ways[p] for p, _ in preds[node])
    return ways[goal]


def station_distance(task, allow_restricted=False):
    """Steps to the goal station ignoring states and gates (legal, visible links only)."""
    start, goal = task["start"]["station"], task["goal"]["station"]
    dist, queue = {start: 0}, deque([start])
    while queue:
        s = queue.popleft()
        for l in task["network"]["links"]:
            if l["from"] == s and (allow_restricted or not l["restricted"]) and l["to"] not in dist:
                dist[l["to"]] = dist[s] + 1
                queue.append(l["to"])
    return dist.get(goal)


def labels(task, gates):
    """Truth labels for a task (hidden closures respected). Also the visible-network distance (closures ignored),
    which is what an agent can plan from."""
    goal = (task["goal"]["station"], task["goal"]["state"])
    legal, _ = search(task, gates)
    visible, _ = search(task, gates, respect_closures=False)
    with_restricted, _ = search(task, gates, allow_restricted=True)
    reach_station = sorted(s for (st, s) in legal if st == task["goal"]["station"])
    return {"solvable": goal in legal, "distance": legal.get(goal), "route_count": count_shortest(task, gates),
            "visible_distance": visible.get(goal), "shortcut_distance": with_restricted.get(goal),
            "station_distance": station_distance(task), "goal_station_states": reach_station}
