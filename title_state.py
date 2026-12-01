from pico2d import SDLK_ESCAPE, SDLK_RETURN, SDLK_SPACE, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN
from pico2d import load_image

import audio_manager
import game_framework
import loading_state
from game_config import asset_path


_background = None


def enter():
    global _background
    _background = load_image(asset_path("title_screen.png"))
    audio_manager.start_title_music()


def exit():
    global _background
    _background = None
    audio_manager.stop_title_music()


def handle_events(event):
    if event.type == SDL_KEYDOWN:
        if event.key in (SDLK_RETURN, SDLK_SPACE):
            game_framework.change_state(loading_state)
        elif event.key == SDLK_ESCAPE:
            game_framework.quit()
    elif event.type == SDL_MOUSEBUTTONDOWN:
        game_framework.change_state(loading_state)


def update(delta_time):
    pass


def draw():
    _background.draw(640, 360, 1280, 720)