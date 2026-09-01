from config_parser import Map, Zone, Connection


class Edge:
        """Connection between two zones."""
        source: Zone
        destination: Zone
        capacity: int
        cost: int


class Graph:
    """Graph representation of drone map."""

    def __init__(self, map_data: Map) -> None:
        print(map_data.nb_drones)
        self._adjacency: dict[str, list[Edge]] = {}
        self._create(map_data)

    def _create(self, map_data: Map) -> None:
        self._adjacency[start_hub.name] = []
        self._adjacency[end_hub.name] = []
        for zone in map_data.zones:
            self._adjacency[zone.name] = []
        
        