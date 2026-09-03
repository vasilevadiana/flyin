from engine import Graph, Path
from config_parser import Zone, ZoneType
import heapq
from typing import Dict, Optional


class Pathfinder:
    """Find efficient paths through the graph."""

    def __init__(self, graph: Graph) -> None:
        self._graph = graph

    def get_movement_cost(self, zone: Zone) -> int:
        """Return the cost of entering a zone."""
        if zone.type == ZoneType.normal:
            return 1
        if zone.type == ZoneType.priority:
            return 1
        if zone.type == ZoneType.restricted:
            return 2
        return 1  # default cost

    def _get_path(self, prev: Dict[str, Optional[str]], start: Zone, end: Zone) -> list[Zone]:
            path: list[Zone] = []
            current_zone_name: Optional[str] = end.name
    
            while current_zone_name is not None:
                path.append(self._graph.get_zone(current_zone_name))
                current_zone_name = prev.get(current_zone_name)
    
            path.reverse()
    
            return path

    def find_shortest_path(self, start: Zone, end: Zone) -> Optional[Path]:
        """Find the lowest-cost path in graph between two zones."""
        print("----------------STARTED FINDING PATH-------------------")

        visited: list[tuple[int, str]] = [(0, start.name)]
        prev: Dict[str, Optional[str]] = {start.name: None}
        distances: Dict[str, int] = {start.name: 0}

        while visited:
            current_distance, current_name = heapq.heappop(visited)
            print(current_name)
            if current_name == end.name:
                break

            known_distance = distances.get(current_name, float("inf"))

            if current_distance > known_distance:
                continue

            print("edges:", [edge.destination.name for edge in self._graph.get_edges(current_name)])
            for edge in self._graph.get_edges(current_name):
                neighbor = edge.destination
                print(neighbor.name)

                if neighbor.type == ZoneType.blocked:
                    continue

                movement_cost = self.get_movement_cost(neighbor)
                new_distance = current_distance + movement_cost
                old_distance = distances.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    distances[neighbor.name] = new_distance
                    prev[neighbor.name] = current_name

                    heapq.heappush(visited, (new_distance, neighbor.name))
            print("____________________________")

        print("distances:", distances)
        if end.name not in distances:
            return None

        path_zones = self._get_path(prev, start, end)
        return Path(zones=path_zones, cost=distances[end.name])

    




