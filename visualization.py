#! /usr/bin/env python3

import pygame as pg
import pygame_widgets as pw
from typing import Any, Callable
from engine import Graph
from config_parser import Zone
from pygame_widgets.button import Button
from pygame_widgets.dropdown import Dropdown
from config_parser import Config, Map, Connection
from simulation import Simulation


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self, maps_names: list[str]):
        self.maps_names: list[str] = maps_names
        self.map: Map | None = None
        self.graph: Graph | None = None
        self.simulate_drones = False
        self.clock = pg.time.Clock()

    def _get_zone_occupancy(self, zone_name: str) -> int:
        """Return how many drones are physically in a zone."""
        simulation = getattr(self, 'simulation', None)
        if simulation is None:
            return 0
        drones = getattr(simulation, 'drones', [])
        return sum(1 for drone in drones
                   if drone.in_transit_to is None
                   and drone.current_zone.name == zone_name)

    def _get_zone_capacity_label(self, zone: Zone) -> str:
        """Return the live occupancy string in the format '3/5'."""
        occupancy = self._get_zone_occupancy(zone.name)
        return f"{occupancy}/{zone.max_drones}"

    def _get_connection_capacity_label(self, connection: Connection) -> str:
        """Return the connection capacity label shown on the line."""
        return str(connection.max_link_capacity)

    def _normalize_zone_coord(self, map: Map) -> Any:
        """Store normalized coordinates (in range (0,1))
        without changing the simulation map."""
        all_zones = [*map.zones, map.start_hub, map.end_hub]

        max_x = max(zone.x for zone in all_zones)
        max_y = max(zone.y for zone in all_zones)
        min_x = min(zone.x for zone in all_zones)
        min_y = min(zone.y for zone in all_zones)
        range_x = max_x - min_x
        range_y = max_y - min_y

        def normalize(value: float,
                      minimum: float,
                      value_range: float) -> float:
            if value_range == 0:
                return 0.5
            return (value - minimum) / value_range

        normalized_coord = {zone.name: (
            normalize(zone.x, min_x, range_x),
            normalize(zone.y, min_y, range_y))
            for zone in all_zones}
        return normalized_coord

    def _draw_zones(self) -> None:
        """Drawing zones in given surface."""
        if self.map is None:
            return

        for zone in [*self.map.zones,
                     self.map.start_hub,
                     self.map.end_hub]:
            zone_norm_coord = self.normalized_coord[zone.name]
            zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)

            try:
                zone_color = pg.Color(zone.color)
            except ValueError:
                zone_color = pg.Color("pink")

            pg.draw.circle(
                self.surface,
                center=zone_surf_coord,
                color=zone_color,
                radius=10,
            )

            occupancy_label = self.font.render(
                self._get_zone_capacity_label(zone), True, "Grey"
            )
            occupancy_rect = occupancy_label.get_rect(
                center=(zone_surf_coord[0], zone_surf_coord[1] + 18)
            )
            self.surface.blit(occupancy_label, occupancy_rect)

            label = self.font.render(zone.name, True, "Grey")
            label_rect = label.get_rect(
                center=(zone_surf_coord[0], zone_surf_coord[1] - 18)
            )
        self.surface.blit(label, label_rect)

    def _draw_connections(self,
                          connection_color: tuple[int, int, int]) -> None:
        """Drawing connections between zones"""
        if self.map is None:
            return
        for conn in self.map.connections:
            zone1_norm_coord = self.normalized_coord[conn.zone1.name]
            zone1_surf_coord = self.coordinates_to_surface(*zone1_norm_coord)
            zone2_norm_coord = self.normalized_coord[conn.zone2.name]
            zone2_surf_coord = self.coordinates_to_surface(*zone2_norm_coord)
            pg.draw.line(surface=self.surface,
                         color=connection_color,
                         start_pos=zone1_surf_coord,
                         end_pos=zone2_surf_coord)

            mid_x = (zone1_surf_coord[0] + zone2_surf_coord[0]) / 2
            mid_y = (zone1_surf_coord[1] + zone2_surf_coord[1]) / 2
            label = pg.font.SysFont('notosans', 12).render(
                self._get_connection_capacity_label(conn),
                True,
                'Grey'
            )
            label_rect = label.get_rect(center=(mid_x, mid_y - 10))
            self.surface.blit(label, label_rect)

    def _draw_drone_on_given_zone(self, zone_name: str) -> None:
        zone_norm_coord = self.normalized_coord[zone_name]
        zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)
        img_rect = self.drone_image.get_rect(center=zone_surf_coord)
        self.surface.blit(self.drone_image, img_rect)

    def _draw_drone_on_connection(self,
                                  source_name: str,
                                  destination_name: str) -> None:
        """Draw a drone halfway along the connection between two zones."""
        source = self.coordinates_to_surface(
            *self.normalized_coord[source_name])
        destination = self.coordinates_to_surface(
            *self.normalized_coord[destination_name])
        middle = ((source[0] + destination[0]) // 2,
                  (source[1] + destination[1]) // 2)
        img_rect = self.drone_image.get_rect(center=middle)
        self.surface.blit(self.drone_image, img_rect)

    def _draw_drones_movement_per_turn(self) -> Any:
        """Advance the simulation for one turn
        and return whether it finished."""
        if not getattr(self, 'simulation', None):
            return False
        finished = self.simulation.step()
        self.clock.tick(1)
        if finished:
            self.simulate_drones = False
        return finished

    def start(self) -> None:
        pg.init()
        self.font = pg.font.SysFont('notosans', 15)
        sans_alias = pg.sysfont.Sysalias.get('sans')
        if sans_alias:
            pg.sysfont.Sysalias['sansserif'] = sans_alias
        lightblue = (91, 152, 206)
        blue = (30, 100, 150)
        lightgreen = (63, 129, 94)
        green = (55, 104, 34)
        connection_color = (165, 165, 165)
        screen_size = (1400, 800)
        screen = pg.display.set_mode(screen_size)
        screen_color = (218, 234, 255)
        screen.fill(screen_color)
        surface_size = (1200, 650)
        surface_pos = (220, 90)
        pg.display.set_caption("dvasileva`s Fly-in")

        self.surface = pg.Surface(surface_size, pg.SRCALPHA)
        self.coordinates_to_surface: Callable[[float, float],
                                              tuple[int, int]] = lambda x, y: (
            int(x * (surface_size[0] * 0.8) + 100),
            int(y * (surface_size[1] * 0.8) + 100)
        )

        drone_img = pg.image.load("ball.png").convert_alpha()
        resized_drone_img = pg.transform.scale(drone_img, (20, 20))
        self.drone_image = resized_drone_img

        def run_simulation() -> None:
            if self.map is not None and self.graph is not None:
                try:
                    self.simulation = Simulation(self.map)
                    self.simulate_drones = True
                    path = self.simulation.pathfinder.find_shortest_path(
                        self.map.start_hub,
                        self.map.end_hub,
                        self.graph,
                        {},
                        {})
                    if path is None:
                        print("No path found from start hub to end hub")
                        self.simulate_drones = False
                except Exception as e:
                    print(e)

        button_dropdown = Dropdown(
                            screen,
                            10, 10,
                            200, 30,
                            name='Select Map',
                            font=self.font,
                            choices=[name.split('/')[-1] for name
                                     in self.maps_names],
                            colour=lightblue,
                            hoverColour=blue,
                            values=self.maps_names,
                            direction='down',
                        )

        def change_map() -> None:
            selected_map = button_dropdown.getSelected()
            if selected_map is not None:
                try:
                    conf = Config(selected_map)
                    self.map = conf.map
                    self.graph = Graph(self.map)
                    self.simulation = Simulation(self.map)
                    self.simulate_drones = False
                    self.normalized_coord = self._normalize_zone_coord(
                        conf.map)
                    self.surface.fill(screen_color)
                    self._draw_connections(connection_color)
                    self._draw_zones()
                    # draw drone on start zone
                    self._draw_drone_on_given_zone(self.map.start_hub.name)
                except Exception as e:
                    print(e)

        button_choose_map = Button(
            screen,
            220, 10,
            120, 30,
            text='Choose Map',
            font=self.font,
            inactiveColour=lightblue,
            hoverColour=blue,
            pressedColour=lightblue,
            onClick=change_map
        )
        button_choose_map

        button_run_simulation = Button(
            screen,
            350, 10,
            120, 30,
            text='Run simulation',
            font=self.font,
            inactiveColour=lightgreen,
            hoverColour=green,
            pressedColour=lightgreen,
            onClick=run_simulation
        )
        button_run_simulation

        running = True
        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    running = False
                    break

            if not running:
                break

            screen.fill(screen_color)

            if self.simulate_drones:
                finished = self._draw_drones_movement_per_turn()
                self.surface.fill(screen_color)
                self._draw_connections(connection_color)
                self._draw_zones()
                for drone in self.simulation.drones:
                    if drone.in_transit_to is not None:
                        self._draw_drone_on_connection(
                            drone.current_zone.name,
                            drone.in_transit_to.name)
                    else:
                        self._draw_drone_on_given_zone(
                            zone_name=drone.current_zone.name)
                if finished:
                    self.simulate_drones = False

            pw.update(events)
            screen.blit(self.surface, surface_pos)
            pg.display.update()

        pg.quit()
