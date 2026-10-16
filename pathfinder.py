from engine import Graph, Path
from config_parser import Zone, ZoneType
import heapq
from typing import Dict, Optional

BLOCKED = 1000000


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

    def _get_zone_occup_cost(self,
                             zone: Zone,
                             zone_occupancy: dict[str, int],
                             end: Zone,
                             hard_capacity: bool) -> int:
        """Return an additional cost based on zone occupancy."""
        if zone.name == end.name:          # end hub never blocks
            return 0
        if zone.max_drones == 0:
            return BLOCKED
        occupancy = zone_occupancy.get(zone.name, 0)
        if hard_capacity and occupancy >= zone.max_drones:
            return BLOCKED
        return (occupancy + 1) * 10

    # def _get_conn_occup_cost(self,
    #                          source_name: str,
    #                          destination_name: str,
    #                          connection_usage:
    #                          dict[frozenset[str], int]) -> int:
    #     """Return an additional cost based on connection usage."""
    #     connection_key = frozenset({source_name, destination_name})
    #     return connection_usage.get(connection_key, 0) * 5

    def find_shortest_path(self,
                           start: Zone,
                           end: Zone,
                           graph: Graph,
                           zone_occupancy: dict[str, int],
                           connection_usage: dict[frozenset[str], int],
                           hard_capacity: bool = True) -> Optional[Path]:
        """Find shortest path from the start zone to end zone ."""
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

                zone_occupation = self._get_zone_occup_cost(
                    neighbor, zone_occupancy, end, hard_capacity)
                if zone_occupation >= BLOCKED:
                    continue

                # conn_occup_cost = self._get_conn_occup_cost(current_name,
                #                                             neighbor.name,
                #                                             connection_usage)

                movement_cost = self._get_movement_cost(neighbor)
                new_distance = (
                    current_distance
                    + movement_cost
                    + zone_occupation
                    # + conn_occup_cost
                )
                old_distance = distances.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    distances[neighbor.name] = new_distance
                    previous[neighbor.name] = current_name
                    heapq.heappush(visited, (new_distance, neighbor.name))

        if end.name not in distances:
            return None

        route = []
        current_name = end.name
        while current_name != start.name:
            route.append(current_name)
            current_name = previous[current_name]

        route.append(start.name)
        route.reverse()
        zones: list[Zone] = []
        for name in route:
            zone = graph.get_zone(name)
            if zone is None:
                raise ValueError(f"Zone '{name}' not found in graph")
            zones.append(zone)
        return Path(zones=zones, cost=distances[end.name])
