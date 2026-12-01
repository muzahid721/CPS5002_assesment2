import heapq
from collections import deque


def bfs(env, start, goal, blocked=None):
    blocked = blocked or ()
    queue = deque([start])
    came_from = {start: None}

    while queue:
        current = queue.popleft()
        if current == goal:
            break
        x, y = current
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nxt = (x + dx, y + dy)
            if nxt in blocked and nxt != goal:
                continue  # other agents are obstacles (the goal cell itself is allowed)
            if env.is_walkable(nxt[0], nxt[1]) and nxt not in came_from:
                queue.append(nxt)
                came_from[nxt] = current

    if goal not in came_from:
        return None  # path not found

    path = []
    node = goal
    while node != start:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path

def dijkstra(env, start, goal, blocked=None):
    blocked = blocked or ()
    pq = [(0, start)]
    came_from = {start: None}
    cost_so_far = {start: 0}
    while pq:
        c, current = heapq.heappop(pq)
        if current == goal:
            break
        if c > cost_so_far[current]:
            continue
        x, y = current
        for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
            nxt = (x + dx, y + dy)
            if not env.is_walkable(nxt[0], nxt[1]):
                continue
            if nxt in blocked and nxt != goal:
                continue
            new = c + env.cost(nxt[0], nxt[1])
            if nxt not in cost_so_far or new < cost_so_far[nxt]:
                cost_so_far[nxt] = new
                came_from[nxt] = current
                heapq.heappush(pq, (new, nxt))
    if goal not in came_from:
        return None
    path = []
    node = goal
    while node != start:
        path.append(node)
        node = came_from[node]
    path.reverse()
    return path
