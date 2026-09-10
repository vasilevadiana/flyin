from config_parser import Config
from visualization import Visualizer


def get_maps_from_folder(folder_path: str) -> list[str]:
    """Get all map file names from the specified folder."""
    import os
    maps = []
    for foldername in os.listdir(folder_path):
        if os.path.isdir(os.path.join(folder_path, foldername)):
            for filename in os.listdir(os.path.join(folder_path, foldername)):
                if filename.endswith(".txt"):
                    maps.append(filename)
    return maps


if __name__ == "__main__":
    # get all maps names from folder maps in root
    maps = get_maps_from_folder("maps")
    print(f"Available maps: {maps}")
    conf = Config(f"maps/challenger/{maps[3]}")
    print(conf.map)
    print(f"""Map: nb_drones={conf.map.nb_drones},
                  start_hub={conf.map.start_hub.name},
                  end_hub={conf.map.end_hub.name},
                  zones={[z.name for z in conf.map.zones]},
                  connections={[f'{c.zone1.name}-{c.zone2.name}' for c in conf.map.connections]}""")

    viz = Visualizer(maps)
    viz.start()
