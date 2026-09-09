#! /usr/bin/env python3

import pygame as pg
import sys
from visualizer_tools import App, Text
import pygame_widgets as pw
from pygame_widgets.button import Button
from pygame_widgets.dropdown import Dropdown


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self, maps, conf_map, drones):
        self.maps = maps
        self.conf_map = conf_map
        self.drones = drones

    def start(self):
        pg.init()
        font = pg.font.SysFont('helvetica', 15)
        lightblue = (91, 152, 206)
        blue = (30, 100, 150)
        lightgreen = (63, 129, 94)
        green = (55, 104, 34)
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

        surface = pg.Surface((100, 100), pg.SRCALPHA)

        while running:
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False

            # rect = rect.move(speed)
            # if rect.left < 0 or rect.right > width:
            #     speed[0] = -speed[0]
            # if rect.top < 0 or rect.bottom > height:
            #     speed[1] = -speed[1]
            screen.fill((226,245,255))
            # screen.blit(drone, rect)
            pw.update(events)
            pg.display.update()


def main() -> None:
    print("Starting vizualization...")
    viz = Visualizer()
    viz.start()
    

if __name__ == "__main__":
    main()
