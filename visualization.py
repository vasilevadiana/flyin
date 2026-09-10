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
        self.drones = None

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


    def draw_zones(self, surface, coordinates_to_surface, font):
        """Drawing zones in given surface"""
        for zone in [*self.map.zones, self.map.start_hub, self.map.end_hub]:
            zone_norm_coord = self.normalized_coordinates[zone.name]
            zone_surf_coord = coordinates_to_surface(*zone_norm_coord)
            if zone.color == "rainbow":
                pg.draw.circle(surface, center=zone_surf_coord, color=pg.Color("pink"), radius=10) # TODO: handle rainbow color
            else:
                pg.draw.circle(surface, center=zone_surf_coord, color=pg.Color(zone.color), radius=10)
            label = font.render(zone.name, True, 'Grey')
            label_rect = label.get_rect(topleft=zone_surf_coord)
            surface.blit(label, label_rect)


    def draw_connections(self, surface, coordinates_to_surface, connection_color):
        """Drawing connections between zones"""
        for conn in self.map.connections:
            zone1_norm_coord = self.normalized_coordinates[conn.zone1.name]
            zone1_surf_coord = coordinates_to_surface(*zone1_norm_coord)
            zone2_norm_coord = self.normalized_coordinates[conn.zone2.name]
            zone2_surf_coord = coordinates_to_surface(*zone2_norm_coord)
            pg.draw.line(surface=surface, color=connection_color, start_pos=zone1_surf_coord, end_pos=zone2_surf_coord)

    def draw_drones(self, surface, turn):
        """Drawing drones movement per turn"""
        print(self.drones[0])


    def make_drones_fly(self, surface) -> bool:
        running = True
        print("QQ")
        img = pg.image.load("ball.png")
        drone = pg.transform.scale(img, (10, 10))
        rect = drone.get_rect()
        speed = [2, 2]
        rect = rect.move(speed)
        if rect.left < 0 or rect.right > 1000:
            speed[0] = -speed[0]
        if rect.top < 0 or rect.bottom > 1000:
            speed[1] = -speed[1]
        # surface.blit(drone, rect)
        return running, drone, rect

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

        surface = pg.Surface(surface_size, pg.SRCALPHA)
        coordinates_to_surface = lambda x, y: (int(x * (surface_size[0] * 0.8) + 100), int(y * (surface_size[1] * 0.8) + 100))


        def run_simulation():
            simulation = Simulation(self.map)
            simulation.create_drones()
            simulation.run()
            self.drones = simulation.drones
            self.simulate_drones = True
            
        
        dropdown = Dropdown(
                            screen, 
                            10, 10, 
                            200, 30,
                            name='Select Map',
                            font=font,
                            choices=self.maps_names,
                            colour=lightblue,
                            hoverColour=blue,
                            values=self.maps_names,
                            direction='down',
                        )

        def change_map():
            conf = Config(f"maps/easy/{dropdown.getSelected()}")
            self.map = conf.map
            self.normalized_coordinates = self._get_normalize_zone_coordinates(conf.map)
            surface.fill(screen_color)
            self.draw_connections(surface, coordinates_to_surface, connection_color)
            self.draw_zones(surface, coordinates_to_surface, font)
            
        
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

        a = 0
        b = 0
        turn = 0
        running = True
        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False

            screen.fill(screen_color)
            if self.simulate_drones:
                # running, drone, rect = self.make_drones_fly(surface)
                # surface.blit(drone, rect)
                surface.fill(screen_color)
                self.draw_connections(surface, coordinates_to_surface, connection_color)
                self.draw_zones(surface, coordinates_to_surface, font)
                self.draw_drones(surface, turn)
                pg.draw.rect(surface, (100, 100, 0), (a, b, 10, 10))
                a += 1
                b += 1
                turn += 1
            pw.update(events)
            screen.blit(surface, (220, 100))
            pg.display.update()


def main() -> None:
    print("Starting vizualization...")
    viz = Visualizer()
    viz.start()
    

if __name__ == "__main__":
    main()
