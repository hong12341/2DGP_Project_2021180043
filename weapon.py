import math

from pico2d import load_image

from game_config import asset_path


class AxeProjectile:
    SPEED = 520
    MAX_DISTANCE = 460
    DAMAGE = 2
    IMAGE_SIZE = 56
    _image = None

    def __init__(self, x, y, target_x, target_y):
        if self.__class__._image is None:
            self.__class__._image = load_image(asset_path("axe_projectile.png"))
        self.image = self.__class__._image
        dx = target_x - x
        dy = target_y - y
        distance = math.hypot(dx, dy) or 1
        self.x = x
        self.y = y
        self.direction_x = dx / distance
        self.direction_y = dy / distance
        self.distance_travelled = 0.0
        self.rotation = 0.0

    def update(self, delta_time):
        travel = min(self.SPEED * delta_time, self.MAX_DISTANCE - self.distance_travelled)
        self.x += self.direction_x * travel
        self.y += self.direction_y * travel
        self.distance_travelled += travel
        self.rotation += delta_time * 24
        return self.distance_travelled < self.MAX_DISTANCE

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        angle = math.atan2(self.direction_y, self.direction_x) + self.rotation
        self.image.rotate_draw(
            angle,
            screen_x,
            screen_y,
            self.IMAGE_SIZE,
            self.IMAGE_SIZE,
        )