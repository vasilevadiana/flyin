from engine import Graph, Path, Drone
from config_parser import Zone, ZoneType
import heapq
from typing import Dict, Optional


class Pathfinder:
    """Find efficient paths through the graph."""

    def _get_movement_cost(self, zone: Zone) -> int:
        """Return the cost of entering a zone."""
        if zone.type == ZoneType.normal:
            return 2
        if zone.type == ZoneType.priority:
            return 1
        if zone.type == ZoneType.restricted:
            return 3
        return 1

    def _get_shortest_distances(self, start: Zone, graph: Graph) -> Optional[Path]:
        """Compute the shortest distance from the start zone to every reachable zone."""
        visited: list[tuple[int, str]] = [(0, start.name)]
        distances: Dict[str, int] = {start.name: 0}
        previous: Dict[str, str] = {}

        while visited:
            current_distance, current_name = heapq.heappop(visited)
            known_distance = distances.get(current_name, float("inf"))

            if current_distance > known_distance:
                continue

            for edge in graph.get_edges(current_name):
                neighbor = edge.destination

                if neighbor.type == ZoneType.blocked:
                    continue

                movement_cost = self._get_movement_cost(neighbor)
                new_distance = current_distance + movement_cost
                old_distance = distances.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    distances[neighbor.name] = new_distance
                    previous[neighbor.name] = current_name
                    heapq.heappush(visited, (new_distance, neighbor.name))

        return distances, previous

    def find_shortest_path(self, start: Zone, end: Zone, graph: Graph) -> list[Path]:
        """Return every valid path whose total cost matches the shortest route."""
        distances, previous = self._get_shortest_distances(start, graph)
        if end.name not in distances:
            return None

        route = []
        current_name = end.name
        while current_name != start.name:
            route.append(current_name)
            current_name = previous[current_name]

        route.append(start.name)
        route.reverse()
        # Convert zone names back to Zone objects 
        zones = [graph.get_zone(name) for name in route]
        return Path(zones=zones, cost=distances[end.name])
