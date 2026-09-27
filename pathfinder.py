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

    def _get_zone_occupation_cost(self, zone: Zone, zone_occupancy: dict[str, int]) -> int:
        """Return an additional cost based on zone occupancy."""
        occupancy = zone_occupancy.get(zone.name, 0)
        if occupancy >= zone.max_drones:
            return 1000000 # TODO maybe inf?
        if zone.max_drones == 0:
            return 1000000
        return occupancy

    def _get_connection_occupation_cost(self, source_name: str, destination_name: str, connection_usage: dict[frozenset[str], int]) -> int:
        """Return an additional cost based on connection usage."""
        connection_key = frozenset({source_name, destination_name})
        return connection_usage.get(connection_key, 0)

    def _get_shortest_distances(self, start: Zone, graph: Graph, zone_occupancy: dict[str, int], connection_usage: dict[frozenset[str], int]) -> Optional[Path]:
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

                zone_occupation = self._get_zone_occupation_cost( neighbor, zone_occupancy)
                if zone_occupation >= 1000000:
                    continue

                connection_occupation_cost = self._get_connection_occupation_cost(current_name, neighbor.name, connection_usage)

                movement_cost = self._get_movement_cost(neighbor)
                new_distance = current_distance + movement_cost + zone_occupation + connection_occupation_cost
                old_distance = distances.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    distances[neighbor.name] = new_distance
                    previous[neighbor.name] = current_name
                    heapq.heappush(visited, (new_distance, neighbor.name))

        return distances, previous

    def find_shortest_path(self, start: Zone, end: Zone, graph: Graph, zone_occupancy: dict[str, int], connection_usage: dict[frozenset[str], int]) -> list[Path]:
        """Return every valid path whose total cost matches the shortest route."""
        distances, previous = self._get_shortest_distances(start, graph, zone_occupancy, connection_usage)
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
