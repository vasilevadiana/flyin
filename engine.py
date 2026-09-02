from config_parser import Map, Zone, Connection
from dataclasses import dataclass


@dataclass(frozen=True)
class Edge:
    """Connection between two zones."""
    source: Zone
    destination: Zone
    capacity: int


class Graph:
    """Graph representation of drone map."""

    def __init__(self, map_data: Map) -> None:
        print(map_data.nb_drones)
        self._adjacency: dict[str, list[Edge]] = {}
        self._create(map_data)

    def _create(self, map_data: Map) -> None:
        self._adjacency[map_data.start_hub.name] = []
        self._adjacency[map_data.end_hub.name] = []
        for zone in map_data.zones:
            self._adjacency[zone.name] = []

        for connection in map_data.connections:
            source = connection.zone1
            destination = connection.zone2
            capacity = connection.max_link_capacity
            self._adjacency[source.name].append(Edge(source, destination, capacity))
            self._adjacency[destination.name].append(Edge(destination, source, capacity))

    def get_edges(self, zone_name: str) -> list[Edge]:
        """Return all edges from given zone"""
        return self._adjacency[zone_name]

    def get_zone(self, zone_name: str) -> Zone:
        """Return a zone by name."""
        return self._adjacency


@dataclass
class Path:
    """Path through the graph"""
    zones: list[Zone]
    cost: int




        