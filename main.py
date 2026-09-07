from config_parser import Config, Map
from engine import Graph, Path, MapState, Drone
from pathfinder import Pathfinder


class Simulation:
    """Current state of the drones on the map."""
    def __init__(self, map: Map) -> None:
        self.map = map
        self.drones = []
        self.graph = Graph(map)
        self.pathfinder = Pathfinder(self.graph, self.drones)
        self.num_turns = 0

    def create_drones(self) -> None:
        """Find path for each drone and set start hun as current."""
        for drone_id in range(1, self.map.nb_drones + 1):
            path = self.pathfinder.find_shortest_path(self.map.start_hub, self.map.end_hub)
            if path is None:
                raise ValueError(f"No path from statr hub to end hub")

            drone = Drone(id=drone_id, current_zone=map.start_hub, path=path)
            self.drones.append(drone)

    def run():
        """Run the simulation until all drones reach the end hub."""
        



if __name__ == "__main__":
    conf = Config("/Users/dianavasileva/Documents/42/Core/Milestone3/Flyin/flyin/maps/easy/02_simple_fork.txt")
    print(conf.map)
    print(f"""Map: nb_drones={conf.map.nb_drones},
                  start_hub={conf.map.start_hub.name},
                  end_hub={conf.map.end_hub.name},
                  zones={[z.name for z in conf.map.zones]},
                  connections={[f'{c.zone1.name}-{c.zone2.name}' for c in conf.map.connections]}""")

    nb_drones = conf.map.nb_drones
    drones = [Drone(id=i, current_zone=conf.map.start_hub) for i in range(nb_drones)]
    map_state = MapState(drones=drones)

    graph = Graph(conf.map)
    pathfinder = Pathfinder(graph)
    path = pathfinder.find_shortest_path(conf.map.start_hub, conf.map.end_hub)
    print("Path: ", [zone.name for zone in path.zones], "\nCost: ", path.cost)
