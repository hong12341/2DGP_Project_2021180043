import random

from pico2d import SDLK_ESCAPE, SDLK_a, SDLK_d, SDLK_DOWN, SDLK_LEFT, SDLK_RIGHT
from pico2d import SDLK_s, SDLK_UP, SDLK_w, SDL_KEYDOWN, SDL_KEYUP
from pico2d import clear_canvas, draw_circle, draw_line, draw_rectangle

import game_framework
import pixel_ui
import title_state
from game_config import SCREEN_HEIGHT, SCREEN_WIDTH
from player import Player
from slime import Slime


MAX_SLIMES = 12
SPAWN_INTERVAL = 1.8
ATTACK_INTERVAL = 0.62
ATTACK_RANGE = 190
NIGHT_SECONDS = 32
DAY_SECONDS = 32

_player = None
_slimes = []
_pressed_keys = set()
_elapsed = 0.0
_spawn_timer = 0.0
_attack_timer = 0.0
_damage_timer = 0.0
_attack_flash = 0.0
_attack_target = None
_game_over = False
_floor_details = []


def enter():
    global _player, _slimes, _pressed_keys, _elapsed, _spawn_timer
    global _attack_timer, _damage_timer, _attack_flash, _attack_target, _game_over
    global _floor_details

    random.seed(17)
    _player = Player()
    _slimes = [
        Slime("slime_green.png", 140, 580, speed=58),
        Slime("slime_green.png", 1130, 110, speed=66),
        Slime("slime_red.png", 1110, 590, speed=80, health=4),
    ]
    _pressed_keys = set()
    _elapsed = 0.0
    _spawn_timer = 0.0
    _attack_timer = 0.0
    _damage_timer = 0.0
    _attack_flash = 0.0
    _attack_target = None
    _game_over = False
    _floor_details = [
        (random.randint(30, SCREEN_WIDTH - 30), random.randint(30, SCREEN_HEIGHT - 30),
         random.randint(12, 38), random.randint(5, 17), random.choice((0, 1)))
        for _ in range(72)
    ]


def exit():
    global _player, _slimes, _pressed_keys
    _player = None
    _slimes = []
    _pressed_keys = set()


def handle_events(event):
    global _game_over

    if event.type == SDL_KEYDOWN:
        _pressed_keys.add(event.key)
        if event.key == SDLK_ESCAPE:
            game_framework.change_state(title_state)
        elif _game_over and event.key in (SDLK_RETURN, SDLK_SPACE):
            enter()
    elif event.type == SDL_KEYUP:
        _pressed_keys.discard(event.key)


def update(delta_time):
    global _elapsed, _spawn_timer, _attack_timer, _damage_timer
    global _attack_flash, _attack_target, _game_over

    if _game_over:
        return

    _elapsed += delta_time
    _spawn_timer += delta_time
    _attack_timer += delta_time
    _damage_timer = max(0.0, _damage_timer - delta_time)
    _attack_flash = max(0.0, _attack_flash - delta_time)
    _player.update(delta_time, _pressed_keys)

    is_night = _elapsed % (NIGHT_SECONDS + DAY_SECONDS) >= DAY_SECONDS
    speed_multiplier = 1.35 if is_night else 1.0
    for slime in _slimes:
        slime.update(delta_time, _player.x, _player.y, speed_multiplier)
        distance = ((_player.x - slime.x) ** 2 + (_player.y - slime.y) ** 2) ** 0.5
        if distance < 43 and _damage_timer <= 0:
            _player.health = max(0, _player.health - 10)
            _damage_timer = 0.55
            if _player.health == 0:
                _game_over = True

    if _spawn_timer >= SPAWN_INTERVAL and len(_slimes) < MAX_SLIMES:
        _spawn_timer = 0.0
        _spawn_slime(is_night)

    if _attack_timer >= ATTACK_INTERVAL and _slimes:
        _attack_timer = 0.0
        target = min(
            _slimes,
            key=lambda slime: (slime.x - _player.x) ** 2 + (slime.y - _player.y) ** 2,
        )
        distance = ((target.x - _player.x) ** 2 + (target.y - _player.y) ** 2) ** 0.5
        if distance <= ATTACK_RANGE:
            target.health -= 1
            _attack_target = (target.x, target.y)
            _attack_flash = 0.12
            if target.health <= 0:
                _slimes.remove(target)
                _player.experience += 1
                if _player.experience >= _player.level * 5:
                    _player.experience -= _player.level * 5
                    _player.level += 1
                    _player.health = min(_player.max_health, _player.health + 15)


def _spawn_slime(is_night):
    edge = random.randrange(4)
    if edge == 0:
        x, y = random.randint(0, SCREEN_WIDTH), SCREEN_HEIGHT + 35
    elif edge == 1:
        x, y = random.randint(0, SCREEN_WIDTH), -35
    elif edge == 2:
        x, y = SCREEN_WIDTH + 35, random.randint(0, SCREEN_HEIGHT)
    else:
        x, y = -35, random.randint(0, SCREEN_HEIGHT)

    red = is_night and random.random() < 0.35
    filename = "slime_red.png" if red else "slime_green.png"
    _slimes.append(Slime(filename, x, y, speed=82 if red else 60, health=4 if red else 3))


def _draw_background(is_night):
    clear_canvas()
    if is_night:
        ground = (25, 47, 42)
        patch_a = (34, 62, 46)
        patch_b = (29, 55, 45)
        accent = (110, 150, 88)
    else:
        ground = (48, 83, 55)
        patch_a = (57, 96, 59)
        patch_b = (42, 75, 52)
        accent = (143, 180, 90)

    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, *ground, filled=True)
    for x, y, width, height, variant in _floor_details:
        color = patch_a if variant else patch_b
        draw_rectangle(x, y, x + width, y + height, *color, filled=True)
    for x, y in ((110, 120), (380, 520), (720, 180), (1010, 470), (1190, 280)):
        draw_rectangle(x, y, x + 5, y + 17, *accent, filled=True)
        draw_rectangle(x - 5, y + 8, x + 11, y + 12, *accent, filled=True)


def _draw_hud(is_night):
    pixel_ui.draw_text("HP", 28, SCREEN_HEIGHT - 42, (250, 220, 184), scale=3)
    pixel_ui.draw_bar(
        76,
        SCREEN_HEIGHT - 44,
        220,
        16,
        _player.health / _player.max_health,
        (214, 83, 74),
    )
    pixel_ui.draw_text("LV", 28, SCREEN_HEIGHT - 76, (250, 220, 184), scale=3)
    pixel_ui.draw_text(str(_player.level), 62, SCREEN_HEIGHT - 76, (255, 227, 120), scale=3)
    needed_experience = _player.level * 5
    pixel_ui.draw_bar(
        96,
        SCREEN_HEIGHT - 74,
        200,
        12,
        _player.experience / needed_experience,
        (146, 205, 103),
    )

    cycle_length = NIGHT_SECONDS + DAY_SECONDS
    cycle_time = _elapsed % cycle_length
    is_night_now = cycle_time >= DAY_SECONDS
    pixel_ui.draw_text(
        "NIGHT" if is_night_now else "DAY",
        SCREEN_WIDTH - 154,
        SCREEN_HEIGHT - 41,
        (171, 210, 149) if is_night_now else (255, 221, 130),
        scale=3,
    )
    indicator_ratio = cycle_time / cycle_length
    pixel_ui.draw_bar(
        SCREEN_WIDTH - 154,
        SCREEN_HEIGHT - 64,
        126,
        8,
        indicator_ratio,
        (147, 190, 130) if is_night else (234, 190, 89),
        background=(28, 42, 35),
    )


def _draw_game_over():
    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 17, 18, 185, filled=True)
    draw_rectangle(430, 268, 850, 442, 25, 43, 37, 245, filled=True)
    draw_rectangle(430, 268, 850, 442, 199, 110, 80)
    pixel_ui.draw_text("GAME OVER", 535, 370, (244, 139, 102), scale=6, spacing=3)
    pixel_ui.draw_text("ENTER RESTART", 526, 326, (226, 218, 172), scale=3, spacing=2)
    pixel_ui.draw_text("ESC TITLE", 562, 294, (153, 191, 142), scale=3, spacing=2)


def draw():
    is_night = _elapsed % (NIGHT_SECONDS + DAY_SECONDS) >= DAY_SECONDS
    _draw_background(is_night)
    for slime in _slimes:
        slime.draw()
    _player.draw()

    if _attack_flash > 0 and _attack_target is not None:
        draw_line(
            _player.x,
            _player.y,
            _attack_target[0],
            _attack_target[1],
            255,
            221,
            130,
            220,
        )
        draw_circle(
            _attack_target[0],
            _attack_target[1],
            12,
            255,
            221,
            130,
            220,
        )

    _draw_hud(is_night)
    if _game_over:
        _draw_game_over()