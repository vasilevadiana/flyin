from enum import Enum
from os import PathLike
from pydantic import BaseModel, model_validator, Field, ValidationError
import re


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
    color: str = Field(default="gray")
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
    def __init__(self, path: str | PathLike[str]) -> None:
        self.line_num: int | None = None
        try:
            self.map = self.parse_config(path)
        except Exception as e:
            line = f"line {self.line_num}: " if self.line_num else ""
            raise ValueError(f"Error parsing the map file: {line}{e}")

    def _get_zone_metadata(self, metadata: str, line: str) ->\
            tuple[str | None, ZoneType, int | None]:
        data = metadata.strip('[').strip(']').split()
        seen: set[str] = set()
        color: str | None = None
        type_: ZoneType = ZoneType.normal
        max_drones: int | None = None
        for item in data:
            if not item:
                continue
            if item.split("=", 1)[0] in seen:
                raise ValueError(f"Duplicate metadata key in line '{line}'")
            seen.add(item.split("=", 1)[0])
            if item.startswith("color="):
                color = item.split("=", 1)[1]
                if color == "":
                    raise ValueError(
                        f"Invalid color definition in line '{line}'")
            elif item.startswith("zone="):
                type_value = item.split("=", 1)[1]
                try:
                    type_ = ZoneType(type_value)
                except ValueError:
                    raise ValueError(
                        f"Invalid zone type definition in line '{line}'")
            elif item.startswith("max_drones="):
                raw_value = item.split("=", 1)[1]
                try:
                    max_drones = int(raw_value)
                except ValueError as e:
                    raise ValueError(f"Invalid max_drones value '{raw_value}' "
                                     f"in line: {repr(line)}. {e}")
            else:
                raise ValueError(f"Unrecognized metadata: '{item}' "
                                 f"in line: {repr(line)}.")
        return color, type_, max_drones

    def _get_connection_metadata(self, metadata: str, line: str) -> int:
        if isinstance(metadata, list):
            data = metadata
        else:
            data = metadata.strip().strip('[').strip(']').split()
        max_capacity = 1
        found = False
        for item in data:
            if not item:
                continue
            if isinstance(item, str) and item.startswith("max_link_capacity="):
                if found:
                    raise ValueError("Duplicate max_link_capacity "
                                     f"in line {repr(line)}")
                found = True
                raw_value = item.split("=", 1)[1]
                try:
                    max_capacity = int(raw_value)
                except Exception:
                    raise ValueError("Invalid max_link_capacity value"
                                     f" '{raw_value}' in line {repr(line)}")
            else:
                raise ValueError(f"Unrecognized metadata: '{item}' "
                                 f"in line: {repr(line)}.")
        return max_capacity

    def _parse_zone(self, line: str, default_max_drones: int = 1) -> Zone:
        line = line.strip()
        if line.count("[") > 1 or line.count("[") != line.count("]"):
            raise ValueError(f"Malformed metadata in line {repr(line)}")
        parts = line.split(":", 1)[1].split('[')[0].split()
        if len(parts) != 3:
            raise ValueError(
                f"Incorrect zone defenition '{repr(line)}'. "
                "Zone definition format should be: "
                "'start_hub|end_hub|hub: <name> <x> <y> [metadata]'. "
                "Hub name should not contain spaces or dashes.")
        name = parts[0].strip()
        try:
            x = int(parts[1].strip())
            y = int(parts[2].strip())
        except ValueError as e:
            raise ValueError("Zone coordinates must be integers"
                             f" in line {repr(line)}. {e}")
        color: str | None = None
        type_: ZoneType = ZoneType.normal
        max_drones = default_max_drones
        match = re.search(r"\[(.*?)\]", line)
        if match:
            metadata = match.group(1)
            color, type_, max_drones_parsed = self._get_zone_metadata(
                metadata, line)
            max_drones = max_drones_parsed \
                if max_drones_parsed is not None else max_drones
        try:
            zone = Zone(name=name,
                        x=x,
                        y=y,
                        color=color or "gray",
                        type=type_,
                        max_drones=max_drones)
        except ValidationError as e:
            raise ValueError(f"Line {line}: invalid zone: "
                             f"{e}. {e.errors()[0]['msg']}")
        return zone

    def _parse_connection(self, line: str, zones: list[Zone]) -> Connection:
        line = line.strip()
        regexp = r"^connection:\s*([^\s-]+)-([^\s-]+)(?:\s*\[(.*?)\])?\s*$"
        match = re.match(regexp, line)
        if not match:
            raise ValueError(f"Error parsing connection line '{repr(line)}': "
                             "parameter missing or invalid format.")

        zone1_name = match.group(1).strip()
        zone2_name = match.group(2).strip()
        metadata = match.group(3) or ""
        max_capacity = self._get_connection_metadata(metadata, line)\
            if metadata else 1

        zone1 = None
        zone2 = None
        for zone in zones:
            if zone.name == zone1_name:
                zone1 = zone.model_copy()
            if zone.name == zone2_name:
                zone2 = zone.model_copy()

        if zone1 is None or zone2 is None:
            raise ValueError("Connection references unknown "
                             f"zones '{zone1_name}' and '{zone2_name}'")

        try:
            conn = Connection(zone1=zone1,
                              zone2=zone2,
                              max_link_capacity=max_capacity)
        except ValidationError as e:
            raise ValueError(
                f"Line {line}: invalid connection "
                f"definition: {e.errors()[0]['msg']}"
            ) from e
        return conn

    def parse_config(self, path: str | PathLike[str]) -> Map:
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                lines = f.readlines()
        except Exception as e:
            raise ValueError(f"Error reading the map file: {e}")

        nb_drones: int | None = None
        start_hub: Zone | None = None
        end_hub: Zone | None = None
        zones: list[Zone] = []
        connections: list[Connection] = []
        all_zones: list[Zone] = []
        fl_start_zone_parsed = 0
        fl_end_zone_parsed = 0
        parsing_state = "nb_drones"  # Initial state
        start_line = end_line = 0
        for lineno, raw_line in enumerate(lines, start=1):
            self.line_num = lineno
            line = raw_line.split("#", 1)[0].strip()
            if line == '' or not line or line.startswith("#"):
                continue

            if parsing_state == "nb_drones":
                if line.startswith("nb_drones:"):
                    raw_nb = line.split(":", 1)[1].strip()
                    try:
                        nb_drones = int(raw_nb)
                    except ValueError:
                        raise ValueError("nb_drones must be an integer, "
                                         f"got '{raw_nb}'")
                    if nb_drones < 1:
                        raise ValueError("nb_drones must be at least 1")
                    parsing_state = "hubs"
                else:
                    raise ValueError("'nb_drones' must be the first "
                                     f"definition, got {repr(line)}")

            elif parsing_state == "hubs":
                if nb_drones is None:
                    raise ValueError("nb_drones parameter is missing")
                if line.startswith("connection:"):
                    if not fl_start_zone_parsed:
                        raise ValueError("No 'start_hub' declared "
                                         "or declared after connection")
                    elif not fl_end_zone_parsed:
                        raise ValueError("No 'end_hub' declared "
                                         "or declared after connection")
                    connection = self._parse_connection(line, all_zones)
                    if connection.zone1.name == connection.zone2.name:
                        raise ValueError("Connection cannot connect the "
                                         f"same zone '{connection.zone1.name}'"
                                         )
                    elif any(existing.zone1.name == connection.zone1.name
                             and existing.zone2.name == connection.zone2.name
                             or existing.zone1.name == connection.zone2.name
                             and existing.zone2.name == connection.zone1.name
                             for existing in connections):
                        raise ValueError("Connection between "
                                         f"'{connection.zone1.name}' "
                                         f"and '{connection.zone2.name}' "
                                         "already exists")
                    else:
                        connections.append(connection)
                    parsing_state = "connections"
                elif line.startswith("start_hub:"):
                    if start_hub is not None:
                        raise ValueError("start_hub declared more than once")
                    start_hub = self._parse_zone(line, nb_drones)
                    if start_hub.name in [z.name for z in all_zones]:
                        raise ValueError(f"Zone name '{start_hub.name}' "
                                         "must be unique")
                    all_zones.append(start_hub)
                    fl_start_zone_parsed = 1
                    start_line = lineno
                elif line.startswith("end_hub:"):
                    if end_hub is not None:
                        raise ValueError("end_hub declared more than once")
                    end_hub = self._parse_zone(line, nb_drones)
                    if end_hub.name in [z.name for z in all_zones]:
                        raise ValueError(f"Zone name '{end_hub.name}' "
                                         "must be unique")
                    all_zones.append(end_hub)
                    fl_end_zone_parsed = 1
                    end_line = lineno
                elif line.startswith("hub:"):
                    zone = self._parse_zone(line)
                    if zone.name in [z.name for z in all_zones]:
                        raise ValueError(f"Zone name '{zone.name}' "
                                         "must be unique")
                    zones.append(zone)
                    all_zones.append(zone)
                elif line.startswith("nb_drones:"):
                    raise ValueError("nb_drones defined more than once")
                else:
                    raise ValueError(f"Unknown line type: {repr(line)}. "
                                     "Expected 'start_hub', 'end_hub', "
                                     "'hub' or 'connection' followed by ':'")

            elif parsing_state == "connections":
                if line.startswith("connection:"):
                    connection = self._parse_connection(line, all_zones)
                    if connection.zone1.name == connection.zone2.name:
                        raise ValueError("Connection cannot connect the same"
                                         f" zone '{connection.zone1.name}'")
                    elif any(existing.zone1.name == connection.zone1.name
                             and existing.zone2.name == connection.zone2.name
                             or existing.zone1.name == connection.zone2.name
                             and existing.zone2.name == connection.zone1.name
                             for existing in connections):
                        raise ValueError("Connection between "
                                         f"'{connection.zone1.name}' "
                                         f"and '{connection.zone2.name}' "
                                         "already exists")
                    else:
                        connections.append(connection)
                elif line.startswith("hub:") \
                        or line.startswith("start_hub:")\
                        or line.startswith("end_hub:"):
                    raise ValueError("All hubs should be declared "
                                     f"before connections: {repr(line)}")
                elif line.startswith("nb_drones:"):
                    raise ValueError("nb_drones defined more than once")
                else:
                    raise ValueError(f"Unknown line type: {repr(line)}. "
                                     "Expected 'start_hub', 'end_hub', "
                                     "'hub' or 'connection' followed by ':'")

        self.line_num = None
        if nb_drones is None:
            raise ValueError("nb_drones parameter is missing")
        if start_hub is None:
            raise ValueError("start_hub parameter is missing")
        if end_hub is None:
            raise ValueError("end_hub parameter is missing")
        if not connections:
            raise ValueError("No connections defined")
        self.line_num = start_line
        if start_hub.max_drones < nb_drones:
            raise ValueError("Start hub max_drones should "
                             "not be less than nb_drones")
        self.line_num = end_line
        if end_hub.max_drones < nb_drones:
            raise ValueError("End hub max_drones should "
                             "not be less than nb_drones")
        self.line_num = start_line \
            if start_hub.type == ZoneType.blocked else end_line
        if ZoneType.blocked in (start_hub.type, end_hub.type):
            raise ValueError("Start and end hubs cannot be blocked zones")
        self.line_num = None

        return Map(nb_drones=nb_drones,
                   start_hub=start_hub,
                   end_hub=end_hub,
                   zones=zones,
                   connections=connections)
