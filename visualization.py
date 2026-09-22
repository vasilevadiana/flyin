#! /usr/bin/env python3

import pygame as pg
import pygame_widgets as pw
from pygame_widgets.button import Button
from pygame_widgets.dropdown import Dropdown
from config_parser import Config, Map
from engine import Graph, Path, Drone
from simulation import Simulation
import time


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self, maps_names: list[str]):
        self.maps_names: list[str] = maps_names
        self.normalized_coordinates = None
        self.map: Map = None
        self.simulate_drones = False
        self.drones_img = []
        self.turn = 0
        self.clock = pg.time.Clock()

    def _get_zone_occupancy(self, zone_name: str) -> int:
        """Return how many drones are currently in a zone."""
        simulation = getattr(self, 'simulation', None)
        if simulation is None:
            return 0
        drones = getattr(simulation, 'drones', [])
        return sum(1 for drone in drones if drone.current_zone.name == zone_name)

    def _get_zone_capacity_label(self, zone) -> str:
        """Return the live occupancy string in the format '3/5'."""
        occupancy = self._get_zone_occupancy(zone.name)
        return f"{occupancy}/{zone.max_drones}"

    def get_zone_capacity_label(self, zone) -> str:
        """Compatibility wrapper used by tests and external callers."""
        return self._get_zone_capacity_label(zone)

    def _get_connection_capacity_label(self, connection) -> str:
        """Return the connection capacity label shown on the line."""
        return str(connection.max_link_capacity)

    def get_connection_capacity_label(self, connection) -> str:
        """Compatibility wrapper used by tests and external callers."""
        return self._get_connection_capacity_label(connection)

    def _get_normalize_zone_coordinates(self, map):
        """Store normalized coordinates (in range (0,1)) without changing the simulation map."""
        all_zones = [*map.zones, map.start_hub, map.end_hub]

        max_x = max(zone.x for zone in all_zones)
        max_y = max(zone.y for zone in all_zones)
        min_x = min(zone.x for zone in all_zones)
        min_y = min(zone.y for zone in all_zones)
        range_x = max_x - min_x
        range_y = max_y - min_y

        def normalize(value, minimum, value_range):
            if value_range == 0:
                return 0.5
            return (value - minimum) / value_range

        normalized_coordinates = {zone.name: (normalize(zone.x, min_x, range_x), normalize(zone.y, min_y, range_y)) for zone in all_zones}
        return normalized_coordinates


    def _draw_zones(self, font):
        """Drawing zones in given surface"""
        for zone in [*self.map.zones, self.map.start_hub, self.map.end_hub]:
            zone_norm_coord = self.normalized_coordinates[zone.name]
            zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)
            try:
                pg.draw.circle(self.surface, center=zone_surf_coord, color=pg.Color(zone.color), radius=10)
            except:
                pg.draw.circle(self.surface, center=zone_surf_coord, color=pg.Color("pink"), radius=10)

            occupancy_label = font.render(self._get_zone_capacity_label(zone), True, 'Grey')
            occupancy_rect = occupancy_label.get_rect(center=(zone_surf_coord[0], zone_surf_coord[1] + 18))
            self.surface.blit(occupancy_label, occupancy_rect)

            label = font.render(zone.name, True, 'Grey')
            label_rect = label.get_rect(center=(zone_surf_coord[0], zone_surf_coord[1] - 18))
            self.surface.blit(label, label_rect)


    def _draw_connections(self, connection_color):
        """Drawing connections between zones"""
        for conn in self.map.connections:
            zone1_norm_coord = self.normalized_coordinates[conn.zone1.name]
            zone1_surf_coord = self.coordinates_to_surface(*zone1_norm_coord)
            zone2_norm_coord = self.normalized_coordinates[conn.zone2.name]
            zone2_surf_coord = self.coordinates_to_surface(*zone2_norm_coord)
            pg.draw.line(surface=self.surface, color=connection_color, start_pos=zone1_surf_coord, end_pos=zone2_surf_coord)

            mid_x = (zone1_surf_coord[0] + zone2_surf_coord[0]) / 2
            mid_y = (zone1_surf_coord[1] + zone2_surf_coord[1]) / 2
            label = pg.font.SysFont('helvetica', 12).render(self._get_connection_capacity_label(conn), True, 'Grey')
            label_rect = label.get_rect(center=(mid_x, mid_y - 10))
            self.surface.blit(label, label_rect)


    def _draw_drone_on_given_zone(self, zone_name: str, surface):
        zone_norm_coord = self.normalized_coordinates[zone_name]
        zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)
        img_rect = self.drone_image.get_rect(center=zone_surf_coord)
        surface.blit(self.drone_image, img_rect)


    def _draw_drones_movement_per_turn(self):
        """Advance the simulation for one turn and return whether it finished."""
        if not getattr(self, 'simulation', None):
            return False
        finished = self.simulation.step()
        self.clock.tick(1)
        self.turn += 1
        if finished:
            self.simulate_drones = False
            print(f"Turns: {self.turn}\n")
        return finished


    def start(self):
        pg.init()
        font = pg.font.SysFont('helvetica', 15)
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
        self.coordinates_to_surface = lambda x, y: (int(x * (surface_size[0] * 0.8) + 100), int(y * (surface_size[1] * 0.8) + 100))

        drone_img = pg.image.load("ball.png").convert_alpha()
        resized_drone_img = pg.transform.scale(drone_img, (20, 20))
        self.drone_image = resized_drone_img


        def run_simulation():
            simulation = Simulation(self.map)
            simulation.create_drones()
            self.simulation = simulation
            self.drones = simulation.drones
            self.simulate_drones = True
            self.turn = 0
            
        
        button_dropdown = Dropdown(
                            screen, 
                            10, 10, 
                            200, 30,
                            name='Select Map',
                            font=font,
                            choices=[name.split('/')[-1] for name in self.maps_names],
                            colour=lightblue,
                            hoverColour=blue,
                            values=self.maps_names,
                            direction='down',
                        )

        def change_map():
            conf = Config(button_dropdown.getSelected())
            self.map = conf.map
            self.normalized_coordinates = self._get_normalize_zone_coordinates(conf.map)
            self.surface.fill(screen_color)
            self._draw_connections(connection_color)
            self._draw_zones(font)
            self._simulate_drones = False
            # draw drone on start zone
            self._draw_drone_on_given_zone(self.map.start_hub.name, self.surface)


        button_choose_map = Button(
                        screen,
                        220, 10,
                        120, 30,
                        text='Choose Map',
                        font=font,
                        inactiveColour=lightblue,
                        hoverColour=blue,
                        pressedColour=lightblue,
                        onClick=change_map
                    )

        button_run_simulation = Button(
                        screen,
                        350, 10,
                        120, 30,
                        text='Run simulation',
                        font=font,
                        inactiveColour=lightgreen,
                        hoverColour=green,
                        pressedColour=lightgreen,
                        onClick=run_simulation
                    )


        running = True
        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False

            screen.fill(screen_color)

            if self.simulate_drones:
                finished = self._draw_drones_movement_per_turn()
                self.surface.fill(screen_color)
                self._draw_connections(connection_color)
                self._draw_zones(font)
                for drone in self.simulation.drones:
                    self._draw_drone_on_given_zone(zone_name=drone.current_zone.name, surface=self.surface)
                if finished:
                    self.simulate_drones = False

            pw.update(events)
            screen.blit(self.surface, surface_pos)
            pg.display.update()
