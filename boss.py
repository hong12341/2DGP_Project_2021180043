import math

from pico2d import load_image

from game_config import asset_path


class SlimeKing:
    FRAME_SIZE = 96
    FRAME_RATE = 6
    MAX_HEALTH = 360
    SPEED = 34
    JUMP_INTERVAL = 5.2
    JUMP_TELEGRAPH = 0.72
    PULSE_INTERVAL = 4.0

    def __init__(self, x, y):
        self.image = load_image(asset_path("slime_king_sheet.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0
        self.facing_left = False
        self.jump_timer = self.JUMP_INTERVAL
        self.jump_target_x = x
        self.jump_target_y = y
        self.jump_elapsed = 0.0
        self.is_jumping = False
        self.pulse_timer = self.PULSE_INTERVAL

    def update(self, delta_time, target_x, target_y):
        self.animation_time += delta_time
        events = []

        if self.is_jumping:
            self.jump_elapsed += delta_time
            progress = min(1.0, self.jump_elapsed / self.JUMP_TELEGRAPH)
            eased = progress * progress * (3.0 - 2.0 * progress)
            self.x = self.jump_start_x + (self.jump_target_x - self.jump_start_x) * eased
            self.y = self.jump_start_y + (self.jump_target_y - self.jump_start_y) * eased
            if progress >= 1.0:
                self.is_jumping = False
                events.append(("jump_land", self.x, self.y))
        else:
            self.jump_timer -= delta_time
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.hypot(dx, dy)
            if distance > 1:
                self.x += dx / distance * self.SPEED * delta_time
                self.y += dy / distance * self.SPEED * delta_time
                self.facing_left = dx < 0
            if self.jump_timer <= 0:
                self.jump_timer = self.JUMP_INTERVAL
                self.jump_start_x = self.x
                self.jump_start_y = self.y
                self.jump_target_x = target_x
                self.jump_target_y = target_y
                self.jump_elapsed = 0.0
                self.is_jumping = True
                events.append(("jump_start", self.jump_target_x, self.jump_target_y))

        self.pulse_timer -= delta_time
        if self.pulse_timer <= 0:
            self.pulse_timer = self.PULSE_INTERVAL
            events.append(("pulse", self.x, self.y))
        return events

    def draw(self, camera):
        frame = int(self.animation_time * self.FRAME_RATE) % 4
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        bounce = math.sin(self.animation_time * 8.0) * 7
        squash = 1.0 + math.sin(self.animation_time * 8.0) * 0.06
        draw_width = int((192 if not self.is_jumping else 216) * squash)
        draw_height = int((192 if not self.is_jumping else 156) / squash)
        screen_y += bounce if not self.is_jumping else 0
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
                draw_width,
                draw_height,
            )
        else:
            self.image.clip_draw(
                frame * self.FRAME_SIZE,
                0,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
                screen_x,
                screen_y,
                draw_width,
                draw_height,
            )


class RecoveryItem:
    IMAGE = None
    PICKUP_RADIUS = 42
    HEAL_AMOUNT = 45

    def __init__(self, x, y):
        if self.__class__.IMAGE is None:
            self.__class__.IMAGE = load_image(asset_path("health_drop.png"))
        self.x = x
        self.y = y
        self.animation_time = 0.0

    def update(self, delta_time):
        self.animation_time += delta_time

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        bob = math.sin(self.animation_time * 5.0) * 4
        self.IMAGE.draw(screen_x, screen_y + bob, 46, 46)


class ExperienceVacuumItem:
    IMAGE = None
    PICKUP_RADIUS = 42

    def __init__(self, x, y):
        if self.__class__.IMAGE is None:
            self.__class__.IMAGE = load_image(asset_path("experience_vacuum.png"))
        self.x = x
        self.y = y
        self.animation_time = 0.0

    def update(self, delta_time):
        self.animation_time += delta_time

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        bob = math.sin(self.animation_time * 5.0) * 4
        self.IMAGE.draw(screen_x, screen_y + bob, 46, 46)


class SupplyChest:
    IMAGE = None
    MAX_HEALTH = 2
    HIT_RADIUS = 30

    def __init__(self, x, y):
        if self.__class__.IMAGE is None:
            self.__class__.IMAGE = load_image(asset_path("supply_chest.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0

    def update(self, delta_time):
        self.animation_time += delta_time

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        bob = math.sin(self.animation_time * 4.0) * 2
        self.IMAGE.draw(screen_x, screen_y + bob, 58, 52)


class VampireBoss:
    FRAME_SIZE = 96
    FRAME_RATE = 6
    MAX_HEALTH = 480

    def __init__(self, x, y):
        self.image = load_image(asset_path("vampire_boss_sheet.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0
        self.facing_left = False

    def update(self, delta_time, target_x, target_y):
        self.animation_time += delta_time
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)
        if distance > 1:
            self.x += dx / distance * 30 * delta_time
            self.y += dy / distance * 30 * delta_time
            self.facing_left = dx < 0
        return []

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
                192,
                192,
            )
        else:
            self.image.clip_draw(
                frame * self.FRAME_SIZE,
                0,
                self.FRAME_SIZE,
                self.FRAME_SIZE,
                screen_x,
                screen_y,
                192,
                192,
            )


class WorldTreeBoss:
    FRAME_SIZE = 96
    FRAME_RATE = 5
    MAX_HEALTH = 650

    def __init__(self, x, y):
        self.image = load_image(asset_path("world_tree_boss_sheet.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0
        self.facing_left = False

    def update(self, delta_time, target_x, target_y):
        self.animation_time += delta_time
        return []

    def draw(self, camera):
        frame = int(self.animation_time * self.FRAME_RATE) % 4
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        pulse = 1.0 + math.sin(self.animation_time * 3.0) * 0.018
        self.image.clip_draw(
            frame * self.FRAME_SIZE,
            0,
            self.FRAME_SIZE,
            self.FRAME_SIZE,
            screen_x,
            screen_y,
            int(224 * pulse),
            int(224 * pulse),
        )