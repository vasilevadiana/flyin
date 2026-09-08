#! /usr/bin/env python3


import pygame as pg
import sys


def main() -> None:
    pg.init()
    screen = pg.display.set_mode((600, 600))
    font =  pg.font.SysFont('Consolas', 25)
    x = 0

    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT:
                pg.quit()
                break
            elif event.type == pg.KEYDOWN:
                if event.key == pg.K_SPACE:
                    pg.quit()
        surface = pg.Surface((100, 100), pg.SRCALPHA)
        label = font.render('hello, world', True, 'Black')

        label_rect = label.get_rect(topright=(600,0))
        screen.fill('White')
        pg.draw.rect(screen, 'Red', pg.Rect(30, 30, 30, 60), 2, 3)
        pg.draw.circle(surface, 'Blue', (0,0), 5)
        screen.blit(surface, (x,0))
        screen.blit(label, label_rect)
        x += 1
        if x >= 600:
            x = -10
        pg.display.update()

if __name__ == "__main__":
    main()