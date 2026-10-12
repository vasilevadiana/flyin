from collections import defaultdict
from typing import Any
from config_parser import Map, ZoneType
from engine import Graph, Drone
from pathfinder import Pathfinder


class Simulation:
    """Current state of the drones on the map."""
    def __init__(self, map: Map) -> None:
        self.map = map
        self.graph = Graph(map)
        self.pathfinder = Pathfinder()
        self.drones = self._create_drones()
        self.num_turns = 0

    def _create_drones(self) -> list[Drone]:
        """Create drones without path to recalculate it later."""
        drones = []

        for drone_id in range(1, self.map.nb_drones + 1):
            drone = Drone(
                id=drone_id,
                current_zone=self.map.start_hub,
                path=None,
                previous_zone=self.map.start_hub,
            )
            drones.append(drone)
        return drones

    def _all_drones_found_path(self) -> bool:
        """Check if all drones have reached the end hub."""
        return all(drone.current_zone == self.map.end_hub
                   for drone in self.drones)

    def _get_connection_capacity(self,
                                 source_name: str,
                                 destination_name: str) -> int:
        """Return connection capacity for a source-destination pair."""
        for edge in self.graph.get_edges(source_name):
            if edge.destination.name == destination_name:
                return edge.capacity
        return 1

    def _count_zone_occupancy(self, zone_name: str) -> int:
        """Count drones currently occupying a zone."""
        return sum(1 for drone in self.drones
                   if drone.current_zone.name == zone_name)

    def _plan_moves(self,
                    drones: list[Drone],
                    zone_occupancy: dict[str, int],
                    hard_capacity: bool) -> dict[int, tuple[Drone, Any, Any]]:
        candidates: dict[int, tuple[Drone, Any, Any]] = {}
        for drone in sorted(drones, key=lambda d: d.id):
            if drone.current_zone == self.map.end_hub:
                continue
            path = self.pathfinder.find_shortest_path(
                drone.current_zone, self.map.end_hub, self.graph,
                zone_occupancy, defaultdict(int), hard_capacity)
            if path is None or len(path.zones) < 2:
                continue
            next_zone = path.zones[1]
            if next_zone.type == ZoneType.blocked:
                continue
            candidates[drone.id] = (drone, path, next_zone)
        return candidates

    def _project_occupancy(self,
                        zone_occupancy: dict[str, int],
                        approved: dict[int, tuple[Drone, Any, Any]]
                        ) -> dict[str, int]:
        """Occupancy after the approved moves have happened."""
        projected = dict(zone_occupancy)
        for drone, _, next_zone in approved.values():
            projected[drone.current_zone.name] -= 1
            projected[next_zone.name] = projected.get(next_zone.name, 0) + 1
        return projected

    def _resolve_moves(self,
                       candidates: dict[int, tuple[Drone, Any, Any]],
                       zone_occupancy: dict[str, int]
                       ) -> dict[int, tuple[Drone, Any, Any]]:
        """Keep the largest set of proposed moves that can all happen in the
        same turn. A zone freed by a departing drone can be entered by
        another drone in this very turn."""
        approved = dict(candidates)
        end_name = self.map.end_hub.name

        changed = True
        while changed:
            changed = False

            by_link: dict[frozenset[str], list[int]] = defaultdict(list)
            for drone_id, (drone, _, next_zone) in approved.items():
                key = frozenset({drone.current_zone.name, next_zone.name})
                by_link[key].append(drone_id)

            for ids in by_link.values():
                drone, _, next_zone = approved[ids[0]]
                capacity = self._get_connection_capacity(
                    drone.current_zone.name, next_zone.name)
                if len(ids) > capacity:
                    for drone_id in sorted(ids)[capacity:]:
                        del approved[drone_id]
                        changed = True
            if changed:
                continue

            departures: dict[str, int] = defaultdict(int)
            arrivals: dict[str, list[int]] = defaultdict(list)
            for drone_id, (drone, _, next_zone) in approved.items():
                departures[drone.current_zone.name] += 1
                if next_zone.name != end_name:      # end hub is unlimited
                    arrivals[next_zone.name].append(drone_id)

            for zone_name, ids in arrivals.items():
                zone = approved[ids[0]][2]
                free = zone.max_drones - (zone_occupancy.get(zone_name, 0)
                                          - departures[zone_name])
                free = max(free, 0)
                if len(ids) > free:
                    for drone_id in sorted(ids)[free:]:
                        del approved[drone_id]
                        changed = True

        return approved
    
    def step(self) -> bool:
        if self._all_drones_found_path():
            return True

        all_zones = {z.name for z in
                    [*self.map.zones, self.map.start_hub, self.map.end_hub]}
        zone_occupancy = {n: self._count_zone_occupancy(n) for n in all_zones}

        candidates = self._plan_moves(self.drones, zone_occupancy, False)
        approved = self._resolve_moves(candidates, zone_occupancy)

        rejected = [d for d in self.drones if d.id not in approved]
        projected = self._project_occupancy(zone_occupancy, approved)
        extra = self._plan_moves(rejected, projected, True)
        approved = self._resolve_moves({**approved, **extra}, zone_occupancy)

        is_going_through_restricted_zone = 0
        moves = []
        for drone_id in sorted(approved):
            drone, path, next_zone = approved[drone_id]
            drone.previous_zone = drone.current_zone
            drone.current_zone = next_zone
            if next_zone.type == ZoneType.restricted:
                is_going_through_restricted_zone += 1
            drone.path = path
            drone.path_index = 1
            moves.append(f"D{drone.id}-{next_zone.name}")

        if is_going_through_restricted_zone == 1:
            self.num_turns += 2
        else:
            self.num_turns += 1
        print(" ".join(moves))

        finished = self._all_drones_found_path()
        if finished:
            print(f"Turns: {self.num_turns}\n") #TODO: make it appear
        return finished
