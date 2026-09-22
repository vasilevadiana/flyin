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

    def get_zone_occupancy(self, zone_name: str) -> int:
        """Return how many drones are currently in a zone."""
        simulation = getattr(self, 'simulation', None)
        if simulation is None:
            return 0
        drones = getattr(simulation, 'drones', [])
        return sum(1 for drone in drones if drone.current_zone.name == zone_name)

    def get_zone_capacity_label(self, zone) -> str:
        """Return the live occupancy string in the format '3/5'."""
        occupancy = self.get_zone_occupancy(zone.name)
        return f"{occupancy}/{zone.max_drones}"

    def get_connection_capacity_label(self, connection) -> str:
        """Return the connection capacity label shown on the line."""
        return str(connection.max_link_capacity)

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


    def draw_zones(self, font):
        """Drawing zones in given surface"""
        for zone in [*self.map.zones, self.map.start_hub, self.map.end_hub]:
            zone_norm_coord = self.normalized_coordinates[zone.name]
            zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)
            try:
                pg.draw.circle(self.surface, center=zone_surf_coord, color=pg.Color(zone.color), radius=10)
            except:
                pg.draw.circle(self.surface, center=zone_surf_coord, color=pg.Color("pink"), radius=10)

            occupancy_label = font.render(self.get_zone_capacity_label(zone), True, 'Grey')
            occupancy_rect = occupancy_label.get_rect(center=(zone_surf_coord[0], zone_surf_coord[1] + 18))
            self.surface.blit(occupancy_label, occupancy_rect)

            label = font.render(zone.name, True, 'Grey')
            label_rect = label.get_rect(center=(zone_surf_coord[0], zone_surf_coord[1] - 18))
            self.surface.blit(label, label_rect)


    def draw_connections(self, connection_color):
        """Drawing connections between zones"""
        for conn in self.map.connections:
            zone1_norm_coord = self.normalized_coordinates[conn.zone1.name]
            zone1_surf_coord = self.coordinates_to_surface(*zone1_norm_coord)
            zone2_norm_coord = self.normalized_coordinates[conn.zone2.name]
            zone2_surf_coord = self.coordinates_to_surface(*zone2_norm_coord)
            pg.draw.line(surface=self.surface, color=connection_color, start_pos=zone1_surf_coord, end_pos=zone2_surf_coord)

            mid_x = (zone1_surf_coord[0] + zone2_surf_coord[0]) / 2
            mid_y = (zone1_surf_coord[1] + zone2_surf_coord[1]) / 2
            label = pg.font.SysFont('helvetica', 12).render(self.get_connection_capacity_label(conn), True, 'Grey')
            label_rect = label.get_rect(center=(mid_x, mid_y - 10))
            self.surface.blit(label, label_rect)


    def draw_drone_on_given_zone(self, zone_name: str, surface):
        zone_norm_coord = self.normalized_coordinates[zone_name]
        zone_surf_coord = self.coordinates_to_surface(*zone_norm_coord)
        img_rect = self.drone_image.get_rect(center=zone_surf_coord)
        surface.blit(self.drone_image, img_rect)


    def draw_drones_movement_per_turn(self):
        """Drawing drones movement per turn"""
        if not getattr(self, 'simulation', None):
            return
        finished = self.simulation.step()

        for drone in self.simulation.drones:
            self.draw_drone_on_given_zone(zone_name=drone.current_zone.name, surface=self.surface)

        self.clock.tick(1)
        self.turn += 1
        if finished:
            self.simulate_drones = False
            print(f"Turns: {self.turn}\n")


    def start(self):
        pg.init()
        font = pg.font.SysFont('helvetica', 15)
        lightblue = (91, 152, 206)
        blue = (30, 100, 150)
        lightgreen = (63, 129, 94)
        green = (55, 104, 34)
        connection_color = (165, 165, 165)
        width = 1200
        height = 800
        screen = pg.display.set_mode((width, height))
        screen_color = (218,234,255)
        screen.fill(screen_color)
        surface_size = (1000, 600)
        pg.display.set_caption("dvasileva`s Fly-in")

        self.surface = pg.Surface(surface_size, pg.SRCALPHA)
        self.coordinates_to_surface = lambda x, y: (int(x * (surface_size[0] * 0.8) + 100), int(y * (surface_size[1] * 0.8) + 100))

        drone_img = pg.image.load("ball.png").convert_alpha()
        resized_drone_img = pg.transform.scale(drone_img, (20, 20))
        self.drone_image = resized_drone_img


        def run_simulation():
            simulation = Simulation(self.map)
            simulation.create_drones()
            # keep simulation instance and step it per frame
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
            self.draw_connections(connection_color)
            self.draw_zones(font)
            self.simulate_drones = False
            # draw drone on start zone
            self.draw_drone_on_given_zone(self.map.start_hub.name, self.surface)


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


        self.turn = 0
        running = True
        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False

            screen.fill(screen_color)

            if self.simulate_drones:
                self.surface.fill(screen_color)
                self.draw_connections(connection_color)
                self.draw_zones(font)
                self.draw_drones_movement_per_turn()
                self.turn += 1

            pw.update(events)
            screen.blit(self.surface, (220, 100))
            pg.display.update()


def main() -> None:
    viz = Visualizer()
    viz.start()
    

if __name__ == "__main__":
    main()
