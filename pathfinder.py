from engine import Graph, Path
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
            return 4
        return 1

    def _get_zone_occup_penalty(self,
                                zone: Zone,
                                zone_occupancy: dict[str, int],
                                end: Zone,
                                hard_capacity: bool) -> float:
        """Return an additional cost based on zone occupancy."""
        if zone.name == end.name:          # end hub never blocks
            return 0
        if zone.max_drones == 0:
            return float('inf')
        occupancy = zone_occupancy.get(zone.name, 0)
        if hard_capacity and occupancy >= zone.max_drones:
            return float('inf')
        return occupancy * 2

    def find_shortest_path(self,
                           start: Zone,
                           end: Zone,
                           graph: Graph,
                           zone_occupancy: dict[str, int],
                           hard_capacity: bool = True) -> Optional[Path]:
        """Find shortest path from the start zone to end zone ."""
        visited: list[tuple[float, str]] = [(0, start.name)]
        best_known_distance: Dict[str, float] = {start.name: 0}
        # which zone led to the cheapest route to each zone
        history: Dict[str, str] = {}

        while visited:
            current_distance, current_name = heapq.heappop(visited)
            known_distance = best_known_distance.get(current_name, float("inf"))

            if current_distance > known_distance:
                continue

            for edge in graph.get_edges(current_name):
                neighbor = edge.destination

                if neighbor.type == ZoneType.blocked:
                    continue

                zone_occup_penalty = self._get_zone_occup_penalty(
                    neighbor, zone_occupancy, end, hard_capacity)
                if zone_occup_penalty == float('inf'):
                    continue

                movement_cost = self._get_movement_cost(neighbor)
                new_distance = (
                    current_distance
                    + movement_cost
                    + zone_occup_penalty
                )
                old_distance = best_known_distance.get(neighbor.name, float("inf"))

                if new_distance < old_distance:
                    best_known_distance[neighbor.name] = new_distance
                    history[neighbor.name] = current_name
                    heapq.heappush(visited, (new_distance, neighbor.name))

        if end.name not in best_known_distance:
            return None

        route = []
        current_name = end.name
        while current_name != start.name:
            route.append(current_name)
            current_name = history[current_name]

        route.append(start.name)
        route.reverse()
        zones: list[Zone] = []
        for zone_name in route:
            zone = graph.get_zone(zone_name)
            if zone is None:
                raise ValueError(f"Zone '{zone_name}' not found in graph")
            zones.append(zone)
        return Path(zones=zones, cost=best_known_distance[end.name])
