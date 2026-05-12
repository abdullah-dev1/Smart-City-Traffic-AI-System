
#search.py 

#Simple route finding using different search methods:

"""

1. BFS  
2. DFS 
3. UCS  
4. A*   

"""

from queue import Queue, PriorityQueue
import data.city_graph as cg
from data.heuristics import heuristic

graph = cg.graph


# ---------------- BFS ---------------- #

def bfs(start, goal):

    if start == goal:
        return [start]

    visited = []
    q = Queue()

    q.put((start, [start]))

    while not q.empty():

        node, path = q.get()

        if node == goal:
            return path

        if node not in visited:

            visited.append(node)

            for n in graph.get(node, {}):
                if n not in visited:
                    q.put((n, path + [n]))

    return None


# ---------------- DFS ---------------- #

def dfs(start, goal):

    if start == goal:
        return [start]

    visited = []
    stack = [(start, [start])]

    while stack:

        node, path = stack.pop()

        if node == goal:
            return path

        if node not in visited:

            visited.append(node)

            for n in graph.get(node, {}):
                if n not in visited:
                    stack.append((n, path + [n]))

    return None


# ---------------- UCS ---------------- #

def ucs(start, goal):

    if start == goal:
        return [start], 0

    visited = []
    pq = PriorityQueue()

    pq.put((0, start, [start]))

    while not pq.empty():

        cost, node, path = pq.get()

        if node == goal:
            return path, cost

        if node not in visited:

            visited.append(node)

            for n, w in graph.get(node, {}).items():
                if n not in visited:
                    pq.put((cost + w, n, path + [n]))

    return None, float("inf")


# ---------------- A* ---------------- #

def astar(start, goal):

    if start == goal:
        return [start], 0

    visited = []
    pq = PriorityQueue()

    pq.put((heuristic.get(start, 0), 0, start, [start]))

    while not pq.empty():

        f, g, node, path = pq.get()

        if node == goal:
            return path, g

        if node not in visited:

            visited.append(node)

            for n, w in graph.get(node, {}).items():

                new_g = g + w
                new_f = new_g + heuristic.get(n, 0)

                pq.put((new_f, new_g, n, path + [n]))

    return None, float("inf")


# ---------------- DISPLAY ---------------- #

def display_route(path, cost=None):

    print("\n----- ROUTE RESULT -----\n")

    if not path:
        print("No route found\n")
        return

    print("Path:")
    print(" -> ".join(path))

    if cost is not None:
        print("Cost:", cost)

    print("\n------------------------\n")


# ---------------- INPUT HELP ---------------- #

def get_location(prompt):

    locations = list(graph.keys())

    while True:

        print("\nAvailable locations:")
        for i, loc in enumerate(locations, 1):
            print(i, loc)

        value = input(prompt + ": ").strip()

        if value in locations:
            return value

        if value.isdigit():
            i = int(value)
            if 1 <= i <= len(locations):
                return locations[i - 1]

        print("Invalid input, try again.")


# ---------------- MAIN MODULE ---------------- #

class SearchModule:

    def search(self, request):

        start = request.get("current_location", "")
        end = request.get("destination", "")
        category = request.get("request_category", "")
        vehicle = request.get("vehicle_type", "Civilian").lower()

        if not start or not end:
            return self._empty("Missing locations")

        emergency = vehicle in ("ambulance", "firetruck", "police")

        # simple decision
        use_bfs = (category == "Route_Request" and not emergency)

        # ---------------- BFS CASE ---------------- #
        if use_bfs:

            path = bfs(start, end)

            if path:
                return {
                    "algorithm": "BFS",
                    "found": True,
                    "path": path,
                    "path_names": path,
                    "total_cost": len(path) - 1,
                    "cost": len(path) - 1,
                    "message": "Shortest path (few steps)"
                }

            return self._empty("No BFS path found")

        # ---------------- A* CASE ---------------- #
        path, cost = astar(start, end)

        if path:
            return {
                "algorithm": "A*",
                "found": True,
                "path": path,
                "path_names": path,
                "total_cost": cost,
                "cost": cost,
                "message": "Best route found (smart search)"
            }

        # ---------------- UCS FALLBACK ---------------- #
        path, cost = ucs(start, end)

        if path:
            return {
                "algorithm": "UCS",
                "found": True,
                "path": path,
                "path_names": path,
                "total_cost": cost,
                "cost": cost,
                "message": "Fallback route found"
            }

        return self._empty("No route found")


    def display_result(self, result):

        print("\n--------------------------")
        print("SEARCH RESULT")
        print("--------------------------")

        print("Algorithm:", result["algorithm"])
        print("Found:", result["found"])

        if result["found"]:
            print("Path:", " -> ".join(result["path"]))
            print("Cost:", result["total_cost"])

        print("Message:", result["message"])
        print("--------------------------")


    def _empty(self, msg):

        return {
            "algorithm": "None",
            "found": False,
            "path": [],
            "path_names": [],
            "total_cost": 0,
            "cost": 0,
            "message": msg
        }