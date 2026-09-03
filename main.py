from config_parser import Config
from engine import Graph
from pathfinder import Pathfinder

if __name__ == "__main__":
    conf = Config("/Users/dianavasileva/Documents/42/Core/Milestone3/Flyin/flyin/maps/easy/01_linear_path.txt")
    print(conf.map)
    print(f"""Map: nb_drones={conf.map.nb_drones},
                  start_hub={conf.map.start_hub.name},
                  end_hub={conf.map.end_hub.name},
                  zones={[z.name for z in conf.map.zones]},
                  connections={[f'{c.zone1.name}-{c.zone2.name}' for c in conf.map.connections]}""")

    graph = Graph(conf.map)
    # print(graph.get_edges("waypoint1"))
    # print(graph.get_edges("start"))

    pathfinder = Pathfinder(graph)
    path = pathfinder.find_shortest_path(conf.map.start_hub, conf.map.end_hub)
    print("Path: ", [zone.name for zone in path.zones], "\nCost: ", path.cost)
