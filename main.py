import sys
from visualization import Visualizer
from pathlib import Path


if __name__ == "__main__":
    try:
        root = Path(sys.argv[1]).resolve()
        if not root.is_dir():
            raise FileNotFoundError(f"Maps folder not found: {root}")
    
        maps = []
        for path in sorted(root.rglob("*")):
            if (path.is_file()
                    and path.suffix.lower() == ".txt"
                    and root in path.resolve().parents):
                maps.append(str(path))

        if not maps:
            print(f"Error: no .txt map files found in '{root}'")
            sys.exit(1)

    except Exception as e:
        print(f"Error: provide valid maps folder path as argument.")
        sys.exit(1)

    viz = Visualizer(maps)
    viz.start()
