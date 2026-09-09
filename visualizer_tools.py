import pygame as pg
from pygame.locals import *
import sys


class App:
    """Create a single-window app with multiple scenes."""

    def __init__(self):
        """Initialize pygame and the application."""
        pg.init()
        flags = RESIZABLE
        App.screen = pg.display.set_mode((640, 240), flags)

        App.running = True

def run(self):
    """Run the main event loop."""
    while App.running:
        for event in pg.event.get():
            if event.type == QUIT:
                App.running = False
    pg.quit()


class Text:
    """Create a text object."""

    def __init__(self, text, pos, **options):
        self.text = text
        self.pos = pos

        self.fontname = None
        self.fontsize = 72
        self.fontcolor = Color('black')
        self.set_font()
        self.render()

    def set_font(self):
        """Set the font from its name and size."""
        self.font = pg.font.Font(self.fontname, self.fontsize)

    def render(self):
        """Render the text into an image."""
        self.img = self.font.render(self.text, True, self.fontcolor)
        self.rect = self.img.get_rect()
        self.rect.topleft = self.pos

    def draw(self):
        """Draw the text image to the screen."""
        App.screen.blit(self.img, self.rect)


if __name__ == '__main__':
    App().run()
