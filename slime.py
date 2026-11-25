import math
import random

from pico2d import load_image

from game_config import WORLD_HEIGHT, WORLD_WIDTH, asset_path


class Slime:
    FRAME_SIZE = 64
    FRAME_RATE = 8

    def __init__(self, filename, x, y, speed=70, health=3):
        self.image = load_image(asset_path(filename))
        self.x = x
        self.y = y
        self.speed = speed
        self.health = health
        self.animation_time = 0.0
        self.facing_left = False
        self.draw_size = self.FRAME_SIZE

    def update(
        self,
        delta_time,
        target_x,
        target_y,
        speed_multiplier=1.0,
        separation_x=0.0,
        separation_y=0.0,
    ):
        self.animation_time += delta_time
        dx = target_x - self.x
        dy = target_y - self.y
        distance = (dx * dx + dy * dy) ** 0.5
        if distance > 1:
            move_x = dx / distance + separation_x * 1.6
            move_y = dy / distance + separation_y * 1.6
        else:
            move_x = separation_x * 1.6
            move_y = separation_y * 1.6

        move_length = (move_x * move_x + move_y * move_y) ** 0.5
        if move_length > 0.001:
            self.x += move_x / move_length * self.speed * speed_multiplier * delta_time
            self.y += move_y / move_length * self.speed * speed_multiplier * delta_time
            self.facing_left = move_x < 0

    def draw(self, camera):
        frame = int(self.animation_time * self.FRAME_RATE) % 4
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        if self.facing_left:
            self.image.clip_composite_draw(
                frame * self.FRAME_SIZE,
                0,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
                0,
                "h",
                screen_x,
                screen_y,
                self.draw_size,
                self.draw_size,
            )
        else:
            self.image.clip_draw(
                frame * self.FRAME_SIZE,
                0,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
                screen_x,
                screen_y,
                self.draw_size,
                self.draw_size,
            )


class Bat(Slime):
    def __init__(self, x, y, speed=525, health=2):
        super().__init__("bat_sheet.png", x, y, speed=speed, health=health)
        angle = random.uniform(0, math.tau)
        self.direction_x = math.cos(angle)
        self.direction_y = math.sin(angle)

    def update(
        self,
        delta_time,
        target_x,
        target_y,
        speed_multiplier=1.0,
        separation_x=0.0,
        separation_y=0.0,
    ):
        self.animation_time += delta_time
        travel = self.speed * speed_multiplier * delta_time
        self.x += self.direction_x * travel
        self.y += self.direction_y * travel

        boundary = self.draw_size / 2
        if self.x < boundary:
            self.x = boundary
            self.direction_x = abs(self.direction_x)
        elif self.x > WORLD_WIDTH - boundary:
            self.x = WORLD_WIDTH - boundary
            self.direction_x = -abs(self.direction_x)
        if self.y < boundary:
            self.y = boundary
            self.direction_y = abs(self.direction_y)
        elif self.y > WORLD_HEIGHT - boundary:
            self.y = WORLD_HEIGHT - boundary
            self.direction_y = -abs(self.direction_y)
        self.facing_left = self.direction_x < 0


class Golem(Slime):
    def __init__(self, x, y, speed=58, health=36):
        super().__init__("golem_sheet.png", x, y, speed=speed, health=health)
        self.draw_size = 96