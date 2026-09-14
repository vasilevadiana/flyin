from config_parser import Config, Map, ZoneType
from engine import Graph, Path, Drone
from pathfinder import Pathfinder

class Simulation:
    """Current state of the drones on the map."""
    def __init__(self, map: Map) -> None:
        self.map = map
        self.drones = []
        self.graph = Graph(map)
        self.pathfinder = Pathfinder(self.graph)
        self.num_turns = 0

    def create_drones(self) -> None:
        """Find path for each drone and set start hun as current."""
        for drone_id in range(1, self.map.nb_drones + 1):
            path = self.pathfinder.find_shortest_path(self.map.start_hub, self.map.end_hub)
            if path is None:
                raise ValueError(f"No path from statr hub to end hub")

            drone = Drone(id=drone_id, current_zone=self.map.start_hub, path=path)
            self.drones.append(drone)

    def all_drones_found_path(self) -> bool:
        """Check if all drones have reached the end hub."""
        return all(drone.current_zone == self.map.end_hub for drone in self.drones)

    def print_drones(self) -> None:
        """Print the current state of all drones."""
        for drone in self.drones:
            print(f"Drone {drone.id}: Current Zone: {drone.current_zone.name}, Path Index: {drone.path_index}")

    def move_drone(self, drone: Drone) -> None:
        """Move the specified drone to the next zone in its path."""
        # if drone.id == 3:
        #     print(f"__________________ Drone {drone.id}: Current Zone: {drone.current_zone.name}, Path Index: {drone.path_index}, Path: {[zone.name for zone in drone.path.zones]} __________________")
        #     print(drone.path.zones[drone.path_index + 1].max_drones)
        #     drone_next_zone = drone.path.zones[drone.path_index + 1]
        #     print(f"Drone {drone.id} is moving to Zone: {drone_next_zone.name}")
        #     print(f"Number of drones in next zone: {len([d for d in self.drones if d.current_zone == drone_next_zone])}")
        #     print(f"Max drones allowed in next zone: {drone_next_zone.max_drones}")

        if drone.current_zone != self.map.end_hub:
            if drone.path and drone.path_index < len(drone.path.zones) - 1\
                and drone.path.zones[drone.path_index + 1].type != ZoneType.blocked\
                and drone.path.zones[drone.path_index + 1].type != ZoneType.restricted\
                and drone.path.zones[drone.path_index + 1].max_drones \
                    >= len([d for d in self.drones if d.current_zone == drone.path.zones[drone.path_index + 1]]):
                next_zone = drone.path.zones[drone.path_index + 1]
                drone.current_zone = next_zone
                drone.path_index += 1

    def run(self) -> int:
        """Run the simulation until all drones reach the end hub."""
        while not self.all_drones_found_path():
            print(f"------------------- Turn {self.num_turns + 1} -------------------")
            self.print_drones()
            for drone in self.drones:
                self.move_drone(drone)
            self.num_turns += 1
        print(f"------------------- Turn {self.num_turns + 1} -------------------")
        self.print_drones()
        return self.num_turns

    def step(self) -> bool:
        """Simulation by one turn. Returns True if all drones have reached the end hub after this step.
        """
        if self.all_drones_found_path():
            return True
        print(f"------------------- Turn {self.num_turns + 1} -------------------")
        self.print_drones()
        for drone in self.drones:
            self.move_drone(drone)
        self.num_turns += 1
        finished = self.all_drones_found_path()
        if finished:
            print(f"------------------- Turn {self.num_turns + 1} -------------------")
            self.print_drones()
        return finished
        