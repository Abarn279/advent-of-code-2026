import heapq
from collections import deque
from dataclasses import dataclass
from itertools import count
from typing import Any


def _identity(node):
    return node


class PriorityQueue:
    ''' Min-heap. Ties are broken by insertion order, so items never need to be comparable. '''

    def __init__(self):
        self.elements = []
        self._counter = count()

    def empty(self):
        return not self.elements

    def put(self, item, priority):
        heapq.heappush(self.elements, (priority, next(self._counter), item))

    def get(self):
        return heapq.heappop(self.elements)[2]

    def __len__(self):
        return len(self.elements)

    def __bool__(self):
        return bool(self.elements)


@dataclass
class SearchResponse:
    found: bool
    cost: Any = None                # cost to final_node
    final_node: Any = None          # the goal reached (first one, in find_all_goals mode)
    visited: set = None             # keys of every node reached
    path: list = None               # nodes from start to final_node, inclusive
    distances: dict = None          # key -> cost from start (bfs / astar / dijkstra)
    all_final_nodes: list = None    # find_all_goals mode: every goal reached...
    all_final_costs: list = None    # ...and the cost to each one


def _build_path(node, parents, get_key_fn):
    path = [node]
    parent = parents[get_key_fn(node)]
    while parent is not None:
        path.append(parent)
        parent = parents[get_key_fn(parent)]
    path.reverse()
    return path


def _goal_response(goals, costs, visited, distances=None):
    if not goals:
        return SearchResponse(False, visited=visited, distances=distances)
    return SearchResponse(True, costs[0], goals[0], visited, distances=distances,
                          all_final_nodes=goals, all_final_costs=costs)


def bfs(start, is_goal_fn, get_neighbors_fn, get_key_fn=_identity, find_all_goals=False):
    '''
    Breadth-first search; every step costs 1, so cost is the shortest number of steps.
    find_all_goals=True keeps searching and records every goal it reaches
    (goals are not expanded further).
    '''
    start_key = get_key_fn(start)
    parents = {start_key: None}
    distances = {start_key: 0}
    q = deque([(start, 0)])
    goals, costs = [], []

    while q:
        current, cost = q.popleft()

        if is_goal_fn(current):
            if not find_all_goals:
                return SearchResponse(True, cost, current, set(parents),
                                      _build_path(current, parents, get_key_fn), distances)
            goals.append(current)
            costs.append(cost)
            continue

        for neighbor in get_neighbors_fn(current):
            neighbor_key = get_key_fn(neighbor)
            if neighbor_key not in parents:
                parents[neighbor_key] = current
                distances[neighbor_key] = cost + 1
                q.append((neighbor, cost + 1))

    return _goal_response(goals, costs, set(parents), distances)


def dfs(start, is_goal_fn, get_neighbors_fn, get_key_fn=_identity, find_all_goals=False):
    '''
    Depth-first search. cost is the depth at which a goal was found, which is
    NOT necessarily the shortest; use bfs for that.
    '''
    stack = [(start, 0, None)]
    parents = {}
    goals, costs = [], []

    while stack:
        current, cost, parent = stack.pop()
        current_key = get_key_fn(current)
        if current_key in parents:
            continue
        parents[current_key] = parent

        if is_goal_fn(current):
            if not find_all_goals:
                return SearchResponse(True, cost, current, set(parents),
                                      _build_path(current, parents, get_key_fn))
            goals.append(current)
            costs.append(cost)
            continue

        for neighbor in get_neighbors_fn(current):
            if get_key_fn(neighbor) not in parents:
                stack.append((neighbor, cost + 1, current))

    return _goal_response(goals, costs, set(parents))


def astar(start, is_goal_fn, heuristic_fn, cost_fn, get_neighbors_fn, get_key_fn=_identity):
    '''
    A* search. heuristic_fn(node) must never overestimate the remaining cost.
    cost_fn(current, neighbor) is the cost of one step.
    '''
    start_key = get_key_fn(start)
    distances = {start_key: 0}
    parents = {start_key: None}
    # Heap entries are (priority, tiebreak, cost, node); the tiebreak counter
    # means nodes are never compared. heappush/heappop are used directly
    # because this loop is the hottest code in most searches.
    tiebreak = count()
    heap = [(heuristic_fn(start), next(tiebreak), 0, start)]
    push, pop = heapq.heappush, heapq.heappop

    while heap:
        _, _, cost, current = pop(heap)
        current_key = get_key_fn(current)
        if cost > distances[current_key]:
            continue  # stale entry: a cheaper route to this node was already found

        if is_goal_fn(current):
            return SearchResponse(True, cost, current, set(distances),
                                  _build_path(current, parents, get_key_fn), distances)

        for neighbor in get_neighbors_fn(current):
            new_cost = cost + cost_fn(current, neighbor)
            neighbor_key = get_key_fn(neighbor)
            old_cost = distances.get(neighbor_key)
            if old_cost is None or new_cost < old_cost:
                distances[neighbor_key] = new_cost
                parents[neighbor_key] = current
                push(heap, (new_cost + heuristic_fn(neighbor), next(tiebreak), new_cost, neighbor))

    return SearchResponse(False, visited=set(distances), distances=distances)


def dijkstra(start, is_goal_fn, cost_fn, get_neighbors_fn, get_key_fn=_identity):
    '''
    A* with no heuristic. Pass is_goal_fn=lambda n: False to explore everything
    and read the shortest cost to every node from response.distances.
    '''
    return astar(start, is_goal_fn, lambda n: 0, cost_fn, get_neighbors_fn, get_key_fn)
