from engine import Graph, Path, Drone
from config_parser import Zone, ZoneType
import heapq
from typing import Dict, Optional


class Pathfinder:
    """Find efficient paths through the graph."""

    def __init__(self, graph: Graph) -> None:
        self._graph = graph

    def _get_occupation_penalty(self, zone: Zone, drones: Optional[list[Drone]] = None) -> int:
        """Add a cost penalty for entering a zone that is already crowded."""
        if not drones:
            return 0

        occupancy = sum(
            1 for drone in drones
            if drone.current_zone is not None and drone.current_zone.name == zone.name
        )
        if occupancy >= zone.max_drones:
            return 1000
        return occupancy * 25

    def _get_movement_cost(self, zone: Zone) -> int:
        """Return the cost of entering a zone."""
        if zone.type == ZoneType.normal:
            return 2
        if zone.type == ZoneType.priority:  # TODO always choose priority!!!
            return 1
        if zone.type == ZoneType.restricted:
            return 3
        return 1  # 1 is default cost

    def _get_path(self, prev: Dict[str, Optional[str]], start: Zone, end: Zone) -> list[Zone]:
        path: list[Zone] = []
        current_zone_name: Optional[str] = end.name

        while current_zone_name is not None:
            path.append(self._graph.get_zone(current_zone_name))
            current_zone_name = prev.get(current_zone_name)

        path.reverse()

        return path

    def _get_shortest_distances(self, start: Zone, drones: Optional[list[Drone]] = None) -> Dict[str, int]:
        """Compute the shortest distance from the start zone to every reachable zone."""
        visited: list[tuple[int, str]] = [(0, start.name)]
        distances: Dict[str, int] = {start.name: 0}

        while visited:
            current_distance, current_name = heapq.heappop(visited)
            known_distance = distances.get(current_name, float("inf"))

            if current_distance > known_distance:
                continue

            for edge in self._graph.get_edges(current_name):
                neighbor = edge.destination

                if neighbor.type == ZoneType.blocked:
                    continue

                movement_cost = self._get_movement_cost(neighbor) + self._get_occupation_penalty(neighbor, drones)
                new_distance = current_distance + movement_cost
                old_distance = distances.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    distances[neighbor.name] = new_distance
                    heapq.heappush(visited, (new_distance, neighbor.name))

        return distances

    def find_all_shortest_paths(self, start: Zone, end: Zone, drones: Optional[list[Drone]] = None) -> list[Path]:
        """Return every valid path whose total cost matches the shortest route."""
        distances = self._get_shortest_distances(start, drones)
        if end.name not in distances:
            return []

        shortest_cost = distances[end.name]
        all_paths: list[Path] = []

        def build_path(current_name: str, current_route: list[Zone], visited: set[str]) -> None:
            if current_name == end.name:
                all_paths.append(Path(zones=list(current_route), cost=shortest_cost))
                return

            for edge in self._graph.get_edges(current_name):
                neighbor = edge.destination
                if neighbor.type == ZoneType.blocked or neighbor.name in visited:
                    continue

                next_cost = distances.get(current_name, float("inf")) + self._get_movement_cost(neighbor) + self._get_occupation_penalty(neighbor, drones)
                if distances.get(neighbor.name, float("inf")) != next_cost:
                    continue

                visited.add(neighbor.name)
                build_path(neighbor.name, current_route + [neighbor], visited)
                visited.remove(neighbor.name)

        build_path(start.name, [start], {start.name})
        return all_paths

    def find_shortest_path(self, start: Zone, end: Zone, drones: Optional[list[Drone]] = None) -> Optional[Path]:
        """Find the lowest-cost path in graph between two zones."""
        paths = self.find_all_shortest_paths(start, end, drones)
        if not paths:
            return None
        return paths[0]
