from config_parser import Map, Zone, Connection, ZoneType
from dataclasses import dataclass
from typing import Optional


@dataclass
class Path:
    """Path through the graph"""
    zones: list[Zone]
    cost: int


@dataclass
class Drone:
    """Represents a drone in the simulation."""
    id: int
    current_zone: Zone
    path: Optional[Path] = None
    path_index: int = 0

    def get_zone(self) -> Zone:
        """Return the current zone of the drone."""
        return self.current_zone

    # def move_to_next_zone(self) -> None:
    #     """Move the drone to the next zone in its path."""
    #     if self.path\
    #         and self.path_index < len(self.path.zones) - 1\
    #         and self.map.get_zone(self.path.zones[self.path_index + 1].name).type != ZoneType.blocked\
    #         and self.map.get_zone(self.path.zones[self.path_index + 1].name).type != ZoneType.restricted\
    #         and self.map.get_zone(self.path.zones[self.path_index + 1].name).max_drones > 0:
    #         self.path_index += 1
    #         self.current_zone = self.path.zones[self.path_index]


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

    def get_zone(self, zone_name: str) -> Optional[Zone]:
        """Return a zone by name."""
        for edges in self._adjacency.values():
            for edge in edges:
                if edge.source.name == zone_name:
                    return edge.source
                if edge.destination.name == zone_name:
                    return edge.destination
        return None





        