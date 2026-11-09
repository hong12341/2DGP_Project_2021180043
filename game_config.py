from pathlib import Path


SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
ROOT_DIR = Path(__file__).resolve().parent


def asset_path(filename):
    return str(ROOT_DIR / filename)