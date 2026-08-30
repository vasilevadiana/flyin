from enum import Enum
from pydantic import BaseModel, model_validator, Field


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
    capacity: int = Field(default=1, ge=1, description="Capacity must be a positive integer")

    @model_validator(mode="after")
    def validate_zone(self) -> "Zone":
        if "-" in self.name:
            raise ValueError(f"Zone name '{self.name}' cannot contain '-'")
        if " " in self.name:
            raise ValueError(f"Zone name '{self.name}' cannot contain spaces")
        return self


class Connection(BaseModel):
    """Class representing a connection between two zones."""
    zone1: Zone
    zone2: Zone
    max_capacity: int = Field(default=1, ge=1, description="Maximum capacity must be a positive integer")


class Map(BaseModel):
    nb_drones: int
    start_hub: Zone
    end_hub: Zone
    zones: list[Zone]
    connections: list[Connection]


class Config:
    """Class representing a map."""
    def __init__(self, path):
        # try:
        #     self.map = self.parse_config(path)
        # except Exception as e:
        #     print(f"Error parsing the map file: {e}")
        #     self.map = None
        self.map = self.parse_config(path)

    def parse_zone_metadata(self, line):
        data = line[0].strip().strip('[').strip(']').split(" ")
        color = None
        type_ = ZoneType.normal
        capacity = 1
        for item in data:
            if item.startswith("color="):
                color = item.split("=")[1]
            elif item.startswith("type="):
                type_ = item.split("=")[1]
            elif item.startswith("capacity="):
                capacity = int(item.split("=")[1])
        return color, type_, capacity

    def parse_connection_metadata(self, line):
        if isinstance(line, list):
            data = line
        else:
            data = line.strip().strip('[').strip(']').split(" ")
        max_capacity = 1
        for item in data:
            if isinstance(item, str) and item.startswith("max_capacity="):
                max_capacity = int(item.split("=")[1])
        return max_capacity

    def parse_zone(self, line) -> Zone:
        parts = line.split(":")[1].strip().split(" ")
        name = parts[0].strip()
        x = int(parts[1].strip())
        y = int(parts[2].strip())
        color = None
        type_ = ZoneType.normal
        capacity = 1
        if len(parts) > 3:
            color, type_, capacity = self.parse_zone_metadata(parts[3:])
        print(f"Parsed zone: name={name}, x={x}, y={y}, color={color}, type={type_}, capacity={capacity}")
        return Zone(name=name, x=x, y=y, color=color, type=type_, capacity=capacity)

    def parse_connection(self, line, zones) -> Connection:
        parts = line.split(" ")[1].strip().split("-")
        zone1_name = parts[0].strip()
        zone2_name = parts[1].strip()
        if len(parts) > 2:
            max_capacity = self.parse_connection_metadata(parts[2:])
        else:
            max_capacity = 1
        zone1 = None
        zone2 = None
        for zone in zones:
            if zone.name == zone1_name:
                zone1 = zone.copy()
                print(f"Found zone1: {zone1}")
            if zone.name == zone2_name:
                zone2 = zone.copy()
                print(f"Found zone2: {zone2}")

        if zone1 is None or zone2 is None:
            raise ValueError(f"Connection references unknown zones '{zone1_name}' and '{zone2_name}'")

        print(f"Final zones: {zone1}, {zone2}")
        conn = Connection(zone1=zone1, zone2=zone2, max_capacity=max_capacity)
        print(conn.zone1)
        return conn

    def parse_config(self, path) -> Map:
        print(f"Parsing map file: {path}")
        try:
            with open(path, "r") as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Error reading the map file: {e}")
            return None

        zones = []
        connections = []
        all_zones = []
        for line in lines:
            if not line or line.startswith("#"):
                continue
            elif line.startswith("nb_drones:"):
                nb_drones = int(line.split(":")[1].strip())
            elif line.startswith("start_hub:"):
                start_hub = self.parse_zone(line)
                all_zones.append(start_hub)
            elif line.startswith("end_hub:"):
                end_hub = self.parse_zone(line)
                all_zones.append(end_hub)
            elif line.startswith("hub:"):
                zone = self.parse_zone(line)
                if zone.name in [z.name for z in zones] or zone.name in [z.name for z in all_zones]:
                    raise ValueError(f"Zone name '{zone.name}' must be unique")
                zones.append(zone)
                all_zones.append(zone)
            elif line.startswith("connection:"):
                connection = self.parse_connection(line, all_zones)
                print(f"Parsed connection: {type(connection)}, {connection}")
                print(f"Checking connection between {type(connection.zone1)} and {type(connection.zone2)}")
                if connection.zone1.name == connection.zone2.name:
                    raise ValueError(f"Connection cannot connect the same zone '{connection.zone1.name}'")
                elif any(existing.zone1.name == connection.zone1.name and existing.zone2.name == connection.zone2.name or
                         existing.zone1.name == connection.zone2.name and existing.zone2.name == connection.zone1.name
                         for existing in connections):
                    raise ValueError(f"Connection between '{connection.zone1.name}' and '{connection.zone2.name}' already exists")
                elif not (
                    any(z.name == connection.zone1.name for z in all_zones) and
                    any(z.name == connection.zone2.name for z in all_zones)
                ):
                    raise ValueError(f"Connection must connect two existing zones '{connection.zone1.name}' and '{connection.zone2.name}'")
                else:
                    connections.append(connection)
        return Map(nb_drones=nb_drones, start_hub=start_hub, end_hub=end_hub, zones=zones, connections=connections)
        
