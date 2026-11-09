from pico2d import SDLK_ESCAPE, SDL_KEYDOWN, load_image

import game_framework
import play_state
from game_config import asset_path


LOADING_SECONDS = 1.6
_background = None
_elapsed = 0.0


def enter():
    global _background, _elapsed
    _background = load_image(asset_path("loading_screen.png"))
    _elapsed = 0.0


def exit():
    global _background
    _background = None


def handle_events(event):
    if event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
        import title_state

        game_framework.change_state(title_state)


def update(delta_time):
    global _elapsed
    _elapsed += delta_time
    if _elapsed >= LOADING_SECONDS:
        game_framework.change_state(play_state)


def draw():
    _background.draw(640, 360, 1280, 720)