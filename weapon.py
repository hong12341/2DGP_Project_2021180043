import math

from pico2d import draw_circle, load_image

from game_config import asset_path


class AxeProjectile:
    SPEED = 520
    MAX_DISTANCE = 460
    DAMAGE = 2
    IMAGE_SIZE = 56
    _image = None

    def __init__(self, x, y, target_x, target_y, damage=None, speed=None, max_distance=None, image_size=None):
        if self.__class__._image is None:
            self.__class__._image = load_image(asset_path("axe_projectile.png"))
        self.image = self.__class__._image
        self.damage = self.DAMAGE if damage is None else damage
        self.speed = self.SPEED if speed is None else speed
        self.max_distance = self.MAX_DISTANCE if max_distance is None else max_distance
        self.image_size = self.IMAGE_SIZE if image_size is None else image_size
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
        travel = min(self.speed * delta_time, self.max_distance - self.distance_travelled)
        self.x += self.direction_x * travel
        self.y += self.direction_y * travel
        self.distance_travelled += travel
        self.rotation += delta_time * 24
        return self.distance_travelled < self.max_distance

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        angle = math.atan2(self.direction_y, self.direction_x) + self.rotation
        self.image.rotate_draw(
            angle,
            screen_x,
            screen_y,
            self.image_size,
            self.image_size,
        )


class LaserBeam:
    _image = None
    DURATION = 0.16

    def __init__(self, x, y, direction_x, direction_y, length, width=26):
        if self.__class__._image is None:
            self.__class__._image = load_image(asset_path("laser_beam.png"))
        self.image = self.__class__._image
        self.x = x
        self.y = y
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.length = length
        self.width = width
        self.remaining = self.DURATION

    def update(self, delta_time):
        self.remaining -= delta_time
        return self.remaining > 0

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        center_x = screen_x + self.direction_x * self.length / 2
        center_y = screen_y + self.direction_y * self.length / 2
        angle = math.atan2(self.direction_y, self.direction_x)
        self.image.rotate_draw(angle, center_x, center_y, self.length, self.width)


class BombProjectile:
    SPEED = 520
    IMAGE_SIZE = 38
    HORIZONTAL_SEEK_SPEED = 150
    _image = None

    def __init__(self, x, y, target_x, target_y, damage, blast_radius, target=None, image_size=None):
        if self.__class__._image is None:
            self.__class__._image = load_image(asset_path("bomb.png"))
        self.image = self.__class__._image
        self.x = x
        self.y = y
        self.direction_x = 0.0
        self.direction_y = -1.0
        self.target_x = target_x
        self.target_y = target_y
        self.target = target
        self.damage = damage
        self.blast_radius = blast_radius
        self.exploded = False
        self.rotation = 0.0
        self.image_size = self.IMAGE_SIZE if image_size is None else image_size

    def update(self, delta_time, targets=None):
        if targets is not None:
            if self.target not in targets:
                self.target = min(
                    targets,
                    key=lambda enemy: (enemy.x - self.x) ** 2 + (enemy.y - self.y) ** 2,
                    default=None,
                )
            if self.target is not None:
                self.target_x = self.target.x
                self.target_y = self.target.y

        horizontal_delta = self.target_x - self.x
        horizontal_step = self.HORIZONTAL_SEEK_SPEED * delta_time
        self.x += max(-horizontal_step, min(horizontal_step, horizontal_delta))

        if self.y - self.target_y <= self.SPEED * delta_time:
            self.y = self.target_y
            self.exploded = True
            return False

        self.y -= self.SPEED * delta_time
        self.direction_x = horizontal_delta / max(1.0, abs(horizontal_delta))
        self.rotation += delta_time * 5
        return True

    def draw(self, camera):
        if not self.exploded:
            shadow_x, shadow_y = camera.world_to_screen(self.target_x, self.target_y)
            shadow_size = max(5, min(18, int(18 - max(0, self.y - self.target_y) / 24)))
            draw_circle(
                int(round(shadow_x)),
                int(round(shadow_y)),
                shadow_size,
                24,
                30,
                26,
                100,
                True,
            )
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        self.image.rotate_draw(self.rotation, screen_x, screen_y, self.image_size, self.image_size)


class CompanionBullet:
    SPEED = 650
    DAMAGE = 1.5
    RADIUS = 5

    def __init__(self, x, y, target_x, target_y, damage=None, image_size=8, max_distance=700):
        dx = target_x - x
        dy = target_y - y
        distance = math.hypot(dx, dy) or 1
        self.x = x
        self.y = y
        self.direction_x = dx / distance
        self.direction_y = dy / distance
        self.distance_travelled = 0.0
        self.max_distance = max_distance
        self.damage = self.DAMAGE if damage is None else damage
        self.image_size = image_size

    def update(self, delta_time):
        travel = min(self.SPEED * delta_time, self.max_distance - self.distance_travelled)
        self.x += self.direction_x * travel
        self.y += self.direction_y * travel
        self.distance_travelled += travel
        return self.distance_travelled < self.max_distance

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        draw_circle(int(screen_x), int(screen_y), max(2, int(self.image_size / 2)),
                255, 220, 112, 255, True)


def draw_shuriken(image, camera, x, y, angle, size=34):
    screen_x, screen_y = camera.world_to_screen(x, y)
    image.rotate_draw(angle, screen_x, screen_y, size, size)