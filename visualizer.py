#! /usr/bin/env python3

import pygame as pg
import sys


class Visualizer():
    """Visualization of drones movement"""
    def __init__(self):
        pass

    def start(self):
        pg.init()
        width = 1200
        height = 800
        screen = pg.display.set_mode((width, height))
        screen.fill('White')
        pg.display.set_caption("dvasileva`s flyin")

        drone = pg.image.load("ball.png")
        rect = drone.get_rect()
        speed = [2, 2]

        running = True

        while running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    pg.quit()
                    running = False

            rect = rect.move(speed)
            if rect.left < 0 or rect.right > width:
                speed[0] = -speed[0]
            if rect.top < 0 or rect.bottom > height:
                speed[1] = -speed[1]

            pg.draw.rect(screen, 'Red', rect, 1)
            screen.blit(drone, rect)

            pg.display.update()


def main() -> None:
    print("Starting vizualization...")
    viz = Visualizer()
    viz.start()
    

if __name__ == "__main__":
    main()
