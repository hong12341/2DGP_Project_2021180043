from pico2d import load_image

from game_config import asset_path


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

    def update(self, delta_time, target_x, target_y, speed_multiplier=1.0):
        self.animation_time += delta_time
        dx = target_x - self.x
        dy = target_y - self.y
        distance = (dx * dx + dy * dy) ** 0.5
        if distance > 1:
            self.x += dx / distance * self.speed * speed_multiplier * delta_time
            self.y += dy / distance * self.speed * speed_multiplier * delta_time
            self.facing_left = dx < 0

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
                self.FRAME_SIZE,
                self.FRAME_SIZE,
            )
        else:
            self.image.clip_draw(
                frame * self.FRAME_SIZE,
                0,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
                screen_x,
                screen_y,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
            )