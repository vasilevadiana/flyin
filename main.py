import sys
from visualization import Visualizer
from pathlib import Path


if __name__ == "__main__":
    MAPS_FOLDER = './maps'
    try:
        root = Path(MAPS_FOLDER).resolve()
        if not root.is_dir():
            raise FileNotFoundError(f"Maps folder not found: {root}")

        maps = []
        for path in sorted(root.rglob("*")):
            if (path.is_file() and path.suffix.lower() == ".txt"):
                maps.append(str(path))

        if not maps:
            print(f"Error: no .txt map files found in '{root}'")
            sys.exit(1)

    except Exception as e:
        print(f"Error: provide valid maps folder path as argument. {e}")
        sys.exit(1)

    viz = Visualizer(maps)
    viz.start()
