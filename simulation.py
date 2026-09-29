from collections import defaultdict
from typing import Optional
from config_parser import Map, ZoneType
from engine import Graph, Drone, Path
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

    def move_drone(self,
                   drone: Drone,
                   zone_occupancy: Optional[dict[str, int]] = None,
                   connection_usage:
                   Optional[dict[frozenset[str], int]] = None) -> bool:
        """Move the drone to the next zone when
        the target zone and link still have capacity."""
        if drone.current_zone == self.map.end_hub or not drone.path:
            return False

        next_index = drone.path_index + 1
        if next_index >= len(drone.path.zones):
            return False

        next_zone = drone.path.zones[next_index]
        if next_zone.type == ZoneType.blocked:
            return False

        if zone_occupancy is None:
            zone_occupancy = {
                zone_name: self._count_zone_occupancy(zone_name)
                for zone_name in
                {z.name for z in
                 [*self.map.zones, self.map.start_hub, self.map.end_hub]}
            }
        if connection_usage is None:
            connection_usage = defaultdict(int)

        current_occupancy = zone_occupancy.get(next_zone.name, 0)
        if current_occupancy + 1 > next_zone.max_drones:
            return False

        connection_key = frozenset({drone.current_zone.name, next_zone.name})
        current_link_usage = connection_usage.get(connection_key, 0)
        link_capacity = self._get_connection_capacity(drone.current_zone.name,
                                                      next_zone.name)
        if current_link_usage + 1 > link_capacity:
            return False

        print(drone.current_zone.type)
        if drone.previous_zone.type == "restricted":
            print("hi")
            drone.previous_zone = drone.previous_zone
            drone.current_zone = drone.previous_zone
        else:
            drone.previous_zone = drone.current_zone
            drone.current_zone = next_zone
        print(f"D{drone.id}-{drone.current_zone.name}", end=' ')
        drone.path_index += 1

        zone_occupancy[drone.previous_zone.name] = max(
            0,
            zone_occupancy.get(drone.previous_zone.name, 0) - 1,
        )
        zone_occupancy[next_zone.name] = current_occupancy + 1
        connection_usage[connection_key] = current_link_usage + 1
        return True

    def step(self) -> bool:
        """Simulation by one turn. Returns True if all drones
        have reached the end hub after this step."""
        finished = self._all_drones_found_path()
        if finished:
            return True

        all_zones = [*self.map.zones, self.map.start_hub, self.map.end_hub]
        zone_occupancy = {zone.name: self._count_zone_occupancy(zone.name)
                          for zone in all_zones}
        connection_usage: dict[frozenset[str], int] = defaultdict(int)

        planned_moves: list[tuple[Drone, Path]] = []
        for drone in sorted(self.drones, key=lambda item: item.id):
            if drone.current_zone == self.map.end_hub:
                continue

            # recalculating the path using the current occupation situation
            path = self.pathfinder.find_shortest_path(drone.current_zone,
                                                      self.map.end_hub,
                                                      self.graph,
                                                      zone_occupancy,
                                                      connection_usage)
            if path is None:
                continue

            drone.path = path
            drone.path_index = 0
            planned_moves.append((drone, path))

        for drone, _ in planned_moves:
            self.move_drone(drone,
                            zone_occupancy=zone_occupancy,
                            connection_usage=connection_usage)

        print("\n", end="")
        self.num_turns += 1
        finished = self._all_drones_found_path()
        if finished:
            print(f"Turns: {self.num_turns}\n")
        return finished
