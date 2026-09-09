#! /usr/bin/env python3

import pygame as pg
import sys
from visualizer_tools import App, Text
import pygame_widgets as pw
from pygame_widgets.button import Button
from pygame_widgets.dropdown import Dropdown


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self, maps_names, conf_map, drones):
        self.maps = maps
        self.conf_map = conf_map
        self.drones = drones

    def _get_zones_position_ranges(self, conf_map):
        """Get the maximum x and y coordinates of the map."""
        max_x = max(zone.x for zone in conf_map.zones)
        max_y = max(zone.y for zone in conf_map.zones)
        max_x = max(max_x, conf_map.start_hub.x, conf_map.end_hub.x)
        max_y = max(max_y, conf_map.start_hub.y, conf_map.end_hub.y)
        min_x = min(zone.x for zone in conf_map.zones)
        min_y = min(zone.y for zone in conf_map.zones)
        min_x = min(min_x, conf_map.start_hub.x, conf_map.end_hub.x)
        min_y = min(min_y, conf_map.start_hub.y, conf_map.end_hub.y)
        if max_x == 0:
            max_x = 1
        if max_y == 0:
            max_y = 1
        return max_x, max_y, min_x, min_y

    def draw_zones(self, surface, coordinates_to_surface):
        """Drawing Map`s zones in given surface"""
        start_point_coord = coordinates_to_surface(self.conf_map.start_hub.x, self.conf_map.start_hub.y)
        end_point_coord = coordinates_to_surface(self.conf_map.end_hub.x, self.conf_map.end_hub.y)
        pg.draw.circle(surface, center=start_point_coord, color=(0,0,0), radius=10)
        pg.draw.circle(surface, center=end_point_coord, color=(0,0,0), radius=10)
        for zone in self.conf_map.zones:
            print(f"Zone {zone.name}: x={zone.x}, y={zone.y} -> surface: {coordinates_to_surface(zone.x, zone.y)}")
            zone_coord = coordinates_to_surface(zone.x, zone.y)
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
        screen.fill((226,245,255))
        pg.display.set_caption("dvasileva`s flyin")

        # drone = pg.image.load("ball.png")
        # rect = drone.get_rect()
        # speed = [2, 2]
        
        dropdown = Dropdown(
                            screen, 
                            10, 10, 
                            200, 30,
                            name='Select Map',
                            font=font,
                            choices=self.maps,
                            colour=lightblue,
                            hoverColour=blue,
                            values=self.maps,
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
        max_x, max_y, min_x, min_y = self._get_zones_position_ranges(self.conf_map)
        # if min_pos
        coordinates_to_surface = lambda x, y: (int(x * surface_size[0]), int(y * surface_size[1] + surface_size[1]/2))

        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False
            self.draw_zones(surface, coordinates_to_surface)
            pg.draw.circle(surface, center=(0,0), color=(100,100,100), radius=10)
            pg.draw.circle(surface, center=surface_size, color=(100,100,100), radius=100)

            # rect = rect.move(speed)
            # if rect.left < 0 or rect.right > width:
            #     speed[0] = -speed[0]
            # if rect.top < 0 or rect.bottom > height:
            #     speed[1] = -speed[1]
            screen.fill((226, 245, 255))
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
