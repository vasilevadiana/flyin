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
    max_drones: int = Field(default=1, ge=1)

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
    max_link_capacity: int = Field(default=1, ge=1)


class Map(BaseModel):
    nb_drones: int
    start_hub: Zone
    end_hub: Zone
    zones: list[Zone]
    connections: list[Connection]


class Config:
    """Class representing a map."""
    def __init__(self, path):
        try:
            self.map = self.parse_config(path)
        except Exception as e:
            print(f"Error parsing the map file: {e}")
            self.map = None
        # self.map = self.parse_config(path)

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
        # TODO: validate that extra doesnt exist and that color is a valid color, type is a valid type, capacity is a positive integer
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
        try:
            parts = line.split(":")[1].strip().split(" ")
            name = parts[0].strip()
            x = int(parts[1].strip())
            y = int(parts[2].strip())
        except Exception:
            raise ValueError(f"Error parsing zone line {repr(line)}: parameter missing or invalid format.")
        color = None
        type_ = ZoneType.normal
        capacity = 1
        if len(parts) > 3:
            color, type_, capacity = self.parse_zone_metadata(parts[3:])
        return Zone(name=name, x=x, y=y, color=color, type=type_, max_drones=capacity)

    def parse_connection(self, line, zones) -> Connection:
        try:
            parts = line.split(" ")[1].strip().split("-")
            zone1_name = parts[0].strip()
            zone2_name = parts[1].strip()
        except Exception:
            raise ValueError(f"Error parsing connection line {repr(line)}: parameter missing or invalid format.")
        if len(parts) > 2:
            max_capacity = self.parse_connection_metadata(parts[2:])
        else:
            max_capacity = 1
        zone1 = None
        zone2 = None
        for zone in zones:
            if zone.name == zone1_name:
                zone1 = zone.copy()
            if zone.name == zone2_name:
                zone2 = zone.copy()

        if zone1 is None or zone2 is None:
            raise ValueError(f"Connection references unknown zones '{zone1_name}' and '{zone2_name}'")

        return Connection(zone1=zone1, zone2=zone2, max_link_capacity=max_capacity)

    def parse_config(self, path) -> Map:
        try:
            with open(path, "r") as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Error reading the map file: {e}")
            return None

        nb_drones = None
        start_hub = None
        end_hub = None
        zones = []
        connections = []
        all_zones = []
        # print(f"----------{lines}----------")
        parsing_state = "nb_drones"  # Initial state
        for line in lines:
            print(repr(line))
            if parsing_state == "nb_drones":
                if repr(line.strip()) == '\n':
                    print("repr(line) = ", repr(line))
                    parsing_state = "hubs"
                    continue
                elif not line or line.startswith("#"):
                    continue
                elif line.startswith("nb_drones:"):
                    nb_drones = int(line.split(":")[1].strip())
                else:
                    raise ValueError(f"Unknown line type1: {line}")
            if parsing_state == 'hubs':
                if line.strip() == '\n':
                    print("repr(line) = ", repr(line))
                    parsing_state = "connections"
                elif not line or line.startswith("#"):
                    continue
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
                else:
                    raise ValueError(f"Unknown line type2: {line}")
            if parsing_state == 'connections':
                if not line or line.startswith("#"):
                    continue
                elif line.startswith("connection:"):
                    connection = self.parse_connection(line, all_zones)
                    if connection.zone1.name == connection.zone2.name:
                        raise ValueError(f"Connection cannot connect the same zone '{connection.zone1.name}'")
                    elif any(existing.zone1.name == connection.zone1.name and existing.zone2.name == connection.zone2.name or
                            existing.zone1.name == connection.zone2.name and existing.zone2.name == connection.zone1.name
                            for existing in connections):
                        raise ValueError(f"Connection between '{connection.zone1.name}' and '{connection.zone2.name}' already exists")
                    else:
                        connections.append(connection)

        if nb_drones is None:
            raise ValueError("nb_drones parameter is missing")
        if start_hub is None:
            raise ValueError("start_hub parameter is missing")
        if end_hub is None:
            raise ValueError("end_hub parameter is missing")
        if not zones:
            raise ValueError("No zones defined")
        if not connections:
            raise ValueError("No connections defined")
        # print(f"""Map: nb_drones={nb_drones}, 
        #       start_hub={start_hub.name}, 
        #       end_hub={end_hub.name}, 
        #       zones={[z.name for z in zones]}, 
        #       connections={[f'{c.zone1.name}-{c.zone2.name}' for c in connections]}""")
        return Map(nb_drones=nb_drones, start_hub=start_hub, end_hub=end_hub, zones=zones, connections=connections)