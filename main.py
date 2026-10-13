import sys
from visualization import Visualizer
from pathlib import Path


def get_maps_from_folder(folder_path: str) -> list[str]:
    """Return all .txt map files in folder_path, at any depth."""
    root = Path(folder_path).resolve()
    if not root.is_dir():
        raise FileNotFoundError(f"Maps folder not found: {root}")

    maps = []
    for path in sorted(root.rglob("*")):
        if (path.is_file()
                and path.suffix.lower() == ".txt"
                and root in path.resolve().parents):
            maps.append(str(path))
    return maps


if __name__ == "__main__":
    try:
        maps = get_maps_from_folder(sys.argv[1])
    except OSError as e:
        print(f"Error: cannot read maps folder: {e}")
        sys.exit(1)

    if not maps:
        print("Error: no .txt map files found in 'maps/'")
        sys.exit(1)

    viz = Visualizer(maps)
    viz.start()
