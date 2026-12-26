"""
Design goal:
    Provide lazy shortest-path traversal over a directed weighted graph
    using Dijkstra's algorithm, exposed through Python's iterator protocol.

Key decisions:
    Store adjacency as dict-of-dicts: graph[source][destination] = weight,
    giving O(1) edge lookup and automatic node creation on add_edge.
    Implement shortest_path as a generator: no computation happens until
    the first next() call, and nodes are yielded one by one.
    Use heapq as the priority queue, giving O((V + E) log V) overall.
    Reject negative weights at insertion time, since Dijkstra requires
    non-negative weights to guarantee optimality.
    Stop as soon as the destination is popped from the priority queue,
    because its distance is final at that moment.

Trade-offs:
    The path itself cannot be yielded until the destination is reached,
    since Dijkstra only knows the final route at that point; laziness
    applies to when computation starts and whether the client consumes
    the path, not to partial-path streaming.
    Memory grows with the number of visited nodes (distance and
    predecessor maps), proportional to the explored subgraph.
"""

from __future__ import annotations

import heapq
from collections.abc import Iterator


class WeightedDigraph:
    """
    Design goal:
        Model a directed weighted graph that can lazily iterate over the
        shortest path between two nodes.

    Key decisions:
        Keep nodes implicit: a node exists once it appears in add_edge.
        Expose shortest_path(start, end) as a generator following
        Python's iterator protocol, so clients use it with a plain for loop.

    Trade-offs:
        Dijkstra does not support negative weights; they are rejected
        eagerly in add_edge instead of silently producing wrong paths.
    """

    def __init__(self) -> None:
        # adjacency list: _graph[source][destination] = weight
        self._graph: dict[str, dict[str, float]] = {}

    def add_edge(self, source: str, destination: str, weight: float) -> None:
        """Add a directed edge source -> destination with the given weight."""
        if weight < 0:
            raise ValueError("Dijkstra requires non-negative weights")
        self._graph.setdefault(source, {})[destination] = weight
        self._graph.setdefault(destination, {})

    def shortest_path(self, start: str, end: str) -> Iterator[str]:
        """
        Yield the nodes on the shortest path from start to end, in order.

        Yields nothing if end is unreachable. Computation starts lazily
        on the first next() call; the client may stop consuming at any
        point and the remaining traversal work is skipped.
        """
        if start == end:
            yield start
            return

        # distances[node] = best known distance from start
        distances: dict[str, float] = {start: 0.0}
        # predecessors[node] = node visited just before node on the best path
        predecessors: dict[str, str] = {}

        # heap entries: (distance_from_start, node)
        heap: list[tuple[float, str]] = [(0.0, start)]

        while heap:
            distance, current = heapq.heappop(heap)

            if distance > distances.get(current, float("inf")):
                continue  # stale entry, a shorter path was already processed

            if current == end:
                break  # destination popped: its shortest distance is final

            for neighbor, weight in self._graph.get(current, {}).items():
                new_distance = distance + weight
                if new_distance < distances.get(neighbor, float("inf")):
                    distances[neighbor] = new_distance
                    predecessors[neighbor] = current
                    heapq.heappush(heap, (new_distance, neighbor))

        if end not in predecessors and end != start:
            return  # unreachable: yield nothing

        path: list[str] = []
        node = end
        while node != start:
            path.append(node)
            node = predecessors[node]
        path.append(start)

        yield from reversed(path)


# Client
if __name__ == "__main__":
    graph = WeightedDigraph()
    graph.add_edge("A", "B", 4)
    graph.add_edge("A", "C", 2)
    graph.add_edge("C", "B", 1)
    graph.add_edge("B", "D", 5)
    graph.add_edge("C", "D", 8)
    graph.add_edge("D", "E", 1)
    graph.add_edge("A", "E", 20)

    print()
    print("Shortest path A -> E:")
    first = True
    for node in graph.shortest_path("A", "E"):
        if not first:
            print(" -> ", end="")
        print(node, end="")
        first = False
    print()

    print()
    print("Shortest path A -> B:")
    first = True
    for node in graph.shortest_path("A", "B"):
        if not first:
            print(" -> ", end="")
        print(node, end="")
        first = False
    print()

    print()
    print("Unreachable path E -> A:")
    first = True
    for node in graph.shortest_path("E", "A"):
        if not first:
            print(" -> ", end="")
        print(node, end="")
        first = False
    if first:
        print("(no path exists)")
    print()
