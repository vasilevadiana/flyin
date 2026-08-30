from enum import Enum
from pydantic import BaseModel, Field


class ZoneType(str, Enum):
    normal = "normal"
    blocked = "blocked"
    restricted = "restricted"
    priority = "priority"    


class Zone(BaseModel):
    """Class representing a zone."""
    name: str
    x: int
    y: int
    color: str
    type: ZoneType
    capacity: int

    @classmethod
    def validate(self):
        if "-" in self.name:
            raise ValueError(f"Zone name '{self.name}' cannot contain '-'")
        if " " in self.name:
            raise ValueError(f"Zone name '{self.name}' cannot contain spaces")
        

class Connection(BaseModel):
    """Class representing a connection between two zones."""
    zone1: Zone
    zone2: Zone
    max_capacity: int = 1


class Map(BaseModel):
    nb_drones: int
    start_hub: Zone
    end_hub: Zone
    zones: set[Zone] # TODO unique zones only
    connections: set[Connection] # TODO unique connections only


class Config:
    """Class representing a map."""
    def __init__(self, path):
        self.path = path
        try:
            self.config = self.parse(path)
        except Exception as e:
            print(f"Error parsing the map file: {e}")
            self.config = None

    def parse(self, path) -> Map:
        print(f"Parsing map file: {path}")
        