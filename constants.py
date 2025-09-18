import os
import sys
import pygame as pg

FPS = 60

SPEED_DEFAULT = 1.0
MAIN_TEXT_SIZE_DEFAULT = 250
LINE_SPACING_DEFAULT = 1.5

DISPLAY_FPS = False
PAUSE_DEFAULT = True

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (100, 0, 0)

pg.font.init()


def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller/Nuitka """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


try:
    GEOMETRIA_BOLD_PATH = resource_path("fonts/Geometria-Bold.ttf")
    GEOMETRIA_REGULAR_PATH = resource_path("fonts/Geometria-Regular.ttf")
    pg.font.Font(GEOMETRIA_BOLD_PATH, 10)
except Exception:
    GEOMETRIA_BOLD_PATH = None
    GEOMETRIA_REGULAR_PATH = None
    print("Warning: Custom fonts not found. Falling back to default system font.")

parameters_text_font = pg.font.Font(GEOMETRIA_REGULAR_PATH, 30) if GEOMETRIA_REGULAR_PATH else pg.font.SysFont("Arial", 30)
button_text_font = pg.font.Font(GEOMETRIA_REGULAR_PATH, 18) if GEOMETRIA_REGULAR_PATH else pg.font.SysFont("Arial", 18)
fps_font = pg.font.Font(GEOMETRIA_BOLD_PATH, 50) if GEOMETRIA_BOLD_PATH else pg.font.SysFont("Arial", 50, True)


try:
    speedometr_img = pg.transform.scale(pg.image.load(resource_path('icons/Speedometr.png')), (30, 30))
    line_spase_img = pg.transform.scale(pg.image.load(resource_path('icons/Line Spacing.png')), (30, 30))
    font_size_img = pg.transform.scale(pg.image.load(resource_path('icons/Font Size.png')), (30, 30))
except Exception as e:
    print(f"Error loading icons: {e}. UI elements might not display correctly.")
    speedometr_img = pg.Surface((30, 30))
    line_spase_img = pg.Surface((30, 30))
    font_size_img = pg.Surface((30, 30))