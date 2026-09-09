#! /usr/bin/env python3

import pygame as pg
import sys
from visualizer_tools import App, Text
import pygame_widgets as pw
from pygame_widgets.button import Button
from pygame_widgets.dropdown import Dropdown


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self, maps_names, map, drones):
        self.maps_names = maps_names
        self.normalized_coordinates = {}
        self.map = self._get_normalize_zone_coordinates(map)
        self.drones = drones

    def _get_normalize_zone_coordinates(self, map):
        """Store normalized coordinates (in range (0,1)) without changing the simulation map."""
        max_x = max(zone.x for zone in map.zones)
        max_y = max(zone.y for zone in map.zones)
        max_x = max(max_x, map.start_hub.x, map.end_hub.x)
        max_y = max(max_y, map.start_hub.y, map.end_hub.y)

        min_x = min(zone.x for zone in map.zones)
        min_y = min(zone.y for zone in map.zones)
        min_x = min(min_x, map.start_hub.x, map.end_hub.x)
        min_y = min(min_y, map.start_hub.y, map.end_hub.y)

        range_x = max_x - min_x
        range_y = max_y - min_y

        def normalize(value, minimum, value_range):
            if value_range == 0:
                return 0.5
            return (value - minimum) / value_range

        all_zones = [*map.zones, map.start_hub, map.end_hub]
        self.normalized_coordinates = {zone.name: (normalize(zone.x, min_x, range_x), normalize(zone.y, min_y, range_y)) for zone in all_zones}
        return map


    def draw_zones(self, surface, coordinates_to_surface):
        """Drawing Map`s zones in given surface"""
        start_x, start_y = self.normalized_coordinates[self.map.start_hub.name]
        end_x, end_y = self.normalized_coordinates[self.map.end_hub.name]
        start_point_coord = coordinates_to_surface(start_x, start_y)
        end_point_coord = coordinates_to_surface(end_x, end_y)
        pg.draw.circle(surface, center=start_point_coord, color=(0,0,0), radius=10)
        pg.draw.circle(surface, center=end_point_coord, color=(0,0,0), radius=10)
        for zone in self.map.zones:
            zone_x, zone_y = self.normalized_coordinates[zone.name]
            zone_coord = coordinates_to_surface(zone_x, zone_y)
            pg.draw.circle(surface, center=zone_coord, color=(0,0,0), radius=10)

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
        pg.display.set_caption("dvasileva`s Fly-in")

        # drone = pg.image.load("ball.png")
        # rect = drone.get_rect()
        # speed = [2, 2]
        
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
    
        def print_value():
            print(dropdown.getSelected())

        button = Button(
                        screen,
                        220, 10,
                        120, 30,
                        text='Run simulation',
                        font=font,
                        inactiveColour=lightgreen,
                        hoverColour=green,
                        pressedColour=lightgreen,
                        onClick=print_value
                    )

        running = True

        surface_size = (1000, 600)
        surface = pg.Surface(surface_size, pg.SRCALPHA)
        coordinates_to_surface = lambda x, y: (int(x * (surface_size[0] * 0.8) + 100), int(y * (surface_size[1] * 0.8) + 100))

        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False
            self.draw_zones(surface, coordinates_to_surface)
            # pg.draw.circle(surface, center=(0,0), color=(100,100,100), radius=10)
            # pg.draw.circle(surface, center=surface_size, color=(100,100,100), radius=100)

            # rect = rect.move(speed)
            # if rect.left < 0 or rect.right > width:
            #     speed[0] = -speed[0]
            # if rect.top < 0 or rect.bottom > height:
            #     speed[1] = -speed[1]
            screen.fill(screen_color)
            # screen.blit(drone, rect)
            pw.update(events)
            screen.blit(surface, (100, 100))
            pg.display.update()


def main() -> None:
    print("Starting vizualization...")
    viz = Visualizer()
    viz.start()
    

if __name__ == "__main__":
    main()
