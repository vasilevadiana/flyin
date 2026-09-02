from engine import Graph, Path
from config_parser import Zone, ZoneType


class Pathfinder:
    """Find efficient paths through the graph."""

    def __init__(self, graph: Graph) -> None:
        self._graph = graph

    def get_movement_cost(zone: Zone) -> int:
        """Return the cost of entering a zone."""
        if zone.type == ZoneType.normal:
            return 1
        if zone.type == ZoneType.priority:
            return 1
        if zone.type == ZoneType.blocked:
            return -1
        if zone.type == ZoneType.restricted:
            return 2

    def find_shortest_path(self, start: Zone, end: Zone) -> Path | None:
        """Find the lowest-cost path in graph between two zones."""
        print("")

        


