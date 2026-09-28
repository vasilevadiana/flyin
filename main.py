from visualization import Visualizer


def get_maps_from_folder(folder_path: str) -> list[str]:
    """Get all map file names from the specified folder."""
    import os
    maps = []
    for foldername in os.listdir(folder_path):
        if os.path.isdir(os.path.join(folder_path, foldername)):
            for filename in os.listdir(os.path.join(folder_path,
                                                    foldername)):
                if filename.endswith(".txt"):
                    maps.append(os.path.join(folder_path,
                                             foldername,
                                             filename))
    return maps


if __name__ == "__main__":
    # get all maps names from folder maps in root
    maps = get_maps_from_folder("maps")
    viz = Visualizer(maps)
    viz.start()
