import math
import random

from pico2d import draw_circle, draw_line, load_image

from game_config import SCREEN_HEIGHT, SCREEN_WIDTH, WORLD_HEIGHT, WORLD_WIDTH, asset_path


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
    FRAME_WIDTH = 128
    FRAME_HEIGHT = 160
    FRAME_RATE = 6
    MAX_HEALTH = 1000
    PATTERN_INTERVAL = 6.0
    DRAIN_INTERVAL = 24.0
    BLOOD_BARRAGE_INTERVAL = 0.55

    def __init__(self, x, y):
        self.image = load_image(asset_path("vampire_boss_sheet.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0
        self.facing_left = False
        self.pattern_timer = 3.0
        self.pattern_index = 0
        self.motion_state = "idle"
        self.split_triggered = False
        self.drain_remaining = 0.0
        self.drain_tick = 0.0
        self.drain_timer = 12.0
        self.blood_barrage_remaining = 0
        self.blood_barrage_timer = 0.0
        self.blood_barrage_shot = 0
        self.blood_barrage_gap = 0
        self.bat_safe_lane = 4
        self.bat_sweep_index = 0

    def update(self, delta_time, target_x, target_y):
        self.animation_time += delta_time
        events = []
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)
        if distance > 1:
            self.x += dx / distance * 30 * delta_time
            self.y += dy / distance * 30 * delta_time
            self.facing_left = dx < 0

        self.pattern_timer -= delta_time
        if self.pattern_timer <= 0:
            self.pattern_timer = self.PATTERN_INTERVAL
            pattern = self.pattern_index % 2
            if pattern == 0:
                orientation = ("horizontal", "vertical")[
                    self.bat_sweep_index % 2
                ]
                target_coordinate = target_y if orientation == "horizontal" else target_x
                lane_spacing = (WORLD_HEIGHT - 240) / 8
                nearest_lane = round((target_coordinate - 120) / lane_spacing)
                lane_shift = self.bat_sweep_index % 3 - 1
                self.bat_safe_lane = max(1, min(7, nearest_lane + lane_shift))
                self.bat_sweep_index += 1
                events.append(("bat_swarm", orientation, self.y))
                self.motion_state = "bat_swarm"
            else:
                self.blood_barrage_remaining = 3
                self.blood_barrage_timer = 0.0
                self.motion_state = "blood_barrage"
            self.pattern_index += 1
        elif self.pattern_timer < self.PATTERN_INTERVAL - 1.2:
            self.motion_state = "idle"

        if self.blood_barrage_remaining:
            self.blood_barrage_timer -= delta_time
            if self.blood_barrage_timer <= 0:
                self.blood_barrage_shot = 3 - self.blood_barrage_remaining
                self.blood_barrage_gap = (
                    self.pattern_index * 5 + self.blood_barrage_shot * 7
                ) % 24
                events.append(("blood_barrage", self.x, self.y))
                self.blood_barrage_remaining -= 1
                self.blood_barrage_timer = self.BLOOD_BARRAGE_INTERVAL

        self.drain_timer -= delta_time
        if self.drain_timer <= 0:
            events.append(("blood_drain", self.x, self.y))
            self.drain_timer = self.DRAIN_INTERVAL

        return events

    def draw(self, camera):
        frame = int(self.animation_time * self.FRAME_RATE) % 4
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        if self.facing_left:
            self.image.clip_composite_draw(
                frame * self.FRAME_WIDTH,
                0,
                self.FRAME_WIDTH,
                self.FRAME_HEIGHT,
                0,
                "h",
                screen_x,
                screen_y,
                224,
                280,
            )
        else:
            self.image.clip_draw(
                frame * self.FRAME_WIDTH,
                0,
                self.FRAME_WIDTH,
                self.FRAME_HEIGHT,
                screen_x,
                screen_y,
                224,
                280,
            )


class WorldTreeBoss:
    FRAME_SIZE = 160
    FRAME_RATE = 5
    MAX_HEALTH = 2700
    PATTERN_INTERVAL = 5.0
    SUMMON_INTERVAL = 4.0
    THORN_INTERVAL = 7.5
    ROOT_BIND_INTERVAL = 9.0

    def __init__(self, x, y):
        self.image = load_image(asset_path("world_tree_boss_sheet.png"))
        self.x = x
        self.y = y
        self.health = self.MAX_HEALTH
        self.animation_time = 0.0
        self.facing_left = False
        self.pattern_timer = 2.0
        self.summon_timer = self.SUMMON_INTERVAL
        self.pattern_index = 0
        self.motion_state = "idle"
        self.phase_two = False
        self.fight_elapsed = 0.0
        self.thorn_timer = 4.0
        self.root_bind_timer = 6.0

    def update(self, delta_time, target_x, target_y):
        self.animation_time += delta_time
        self.fight_elapsed += delta_time
        events = []
        if not self.phase_two and self.health <= self.MAX_HEALTH * 0.5:
            self.phase_two = True
            self.pattern_timer = min(self.pattern_timer, 1.2)
            events.append(("world_tree_awaken", self.x, self.y))

        self.summon_timer -= delta_time
        if self.summon_timer <= 0:
            self.summon_timer = 3.2 if self.phase_two else self.SUMMON_INTERVAL
            events.append(("world_summon", self.x, self.y))

        self.thorn_timer -= delta_time
        if self.thorn_timer <= 0:
            self.thorn_timer = 5.5 if self.phase_two else self.THORN_INTERVAL
            events.append(("thorn_strike", target_x, target_y))

        self.root_bind_timer -= delta_time
        if self.root_bind_timer <= 0:
            self.root_bind_timer = 6.5 if self.phase_two else self.ROOT_BIND_INTERVAL
            events.append(("root_bind", target_x, target_y))

        self.pattern_timer -= delta_time
        if self.pattern_timer <= 0:
            self.pattern_timer = 3.4 if self.phase_two else self.PATTERN_INTERVAL
            pattern = self.pattern_index % 3
            if pattern == 0:
                events.append(("root_burst", target_x, target_y))
                self.motion_state = "root_burst"
            elif pattern == 1:
                events.append(("poison_phase", self.x, self.y))
                self.motion_state = "poison"
            else:
                events.append(("root_barrage", target_x, target_y))
                self.motion_state = "root_barrage"
            self.pattern_index += 1
        elif self.pattern_timer < self.PATTERN_INTERVAL - 1.0:
            self.motion_state = "idle"
        return events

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
            int(320 * pulse),
            int(320 * pulse),
        )


class BossBatProjectile:
    IMAGE = None
    FRAME_SIZE = 64
    DAMAGE = 10

    def __init__(self, x, y, direction_x, direction_y, speed=180):
        if self.__class__.IMAGE is None:
            self.__class__.IMAGE = load_image(asset_path("bat_sheet.png"))
        self.x = x
        self.y = y
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.speed = speed
        self.animation_time = 0.0
        self.alive = True

    def update(self, delta_time):
        self.animation_time += delta_time
        self.x += self.direction_x * self.speed * delta_time
        self.y += self.direction_y * self.speed * delta_time
        if (self.x < -80 or self.x > WORLD_WIDTH + 80
            or self.y < -80 or self.y > WORLD_HEIGHT + 80):
            self.alive = False
        return self.alive

    def draw(self, camera):
        frame = int(self.animation_time * 8) % 4
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        if (screen_x < -self.FRAME_SIZE or screen_x > SCREEN_WIDTH + self.FRAME_SIZE
            or screen_y < -self.FRAME_SIZE or screen_y > SCREEN_HEIGHT + self.FRAME_SIZE):
            return
        if self.direction_x < 0:
            self.__class__.IMAGE.clip_composite_draw(
                frame * self.FRAME_SIZE, 0, self.FRAME_SIZE, self.FRAME_SIZE,
                0, "h", screen_x, screen_y, 64, 64,
            )
        else:
            self.__class__.IMAGE.clip_draw(
                frame * self.FRAME_SIZE, 0, self.FRAME_SIZE, self.FRAME_SIZE,
                screen_x, screen_y, 64, 64,
            )


class BloodProjectile:
    DAMAGE = 8
    RADIUS = 10

    def __init__(self, x, y, direction_x, direction_y, speed=300):
        self.x = x
        self.y = y
        self.direction_x = direction_x
        self.direction_y = direction_y
        self.speed = speed
        self.alive = True

    def update(self, delta_time):
        self.x += self.direction_x * self.speed * delta_time
        self.y += self.direction_y * self.speed * delta_time
        if (self.x < -self.RADIUS or self.x > WORLD_WIDTH + self.RADIUS
                or self.y < -self.RADIUS or self.y > WORLD_HEIGHT + self.RADIUS):
            self.alive = False
        return self.alive

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        x = int(round(screen_x))
        y = int(round(screen_y))
        draw_circle(x, y, self.RADIUS, 104, 20, 33, 235, True)
        draw_circle(x - 2, y + 2, 4, 255, 104, 115, 245, True)


class WorldRootProjectile:
    DAMAGE = 18
    RADIUS = 15
    SNARE_DURATION = 1.35

    def __init__(self, x, y, target_x, target_y, speed=340, damage=None, snare_duration=None):
        dx = target_x - x
        dy = target_y - y
        distance = math.hypot(dx, dy) or 1
        self.x = x
        self.y = y
        self.direction_x = dx / distance
        self.direction_y = dy / distance
        self.speed = speed
        self.damage = self.DAMAGE if damage is None else damage
        self.snare_duration = self.SNARE_DURATION if snare_duration is None else snare_duration
        self.alive = True

    def update(self, delta_time):
        self.x += self.direction_x * self.speed * delta_time
        self.y += self.direction_y * self.speed * delta_time
        if (self.x < -self.RADIUS or self.x > WORLD_WIDTH + self.RADIUS
                or self.y < -self.RADIUS or self.y > WORLD_HEIGHT + self.RADIUS):
            self.alive = False
        return self.alive

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        x = int(round(screen_x))
        y = int(round(screen_y))
        normal_x = -self.direction_y
        normal_y = self.direction_x
        tail_x = x - int(self.direction_x * 40)
        tail_y = y - int(self.direction_y * 40)
        draw_line(tail_x, tail_y, x, y, 74, 105, 47)
        draw_line(tail_x + int(normal_x * 4), tail_y + int(normal_y * 4),
                  x, y, 126, 164, 67)
        for distance, side in ((12, -1), (25, 1), (35, -1)):
            branch_x = x - int(self.direction_x * distance)
            branch_y = y - int(self.direction_y * distance)
            tip_x = branch_x + int(normal_x * side * 13)
            tip_y = branch_y + int(normal_y * side * 13)
            draw_line(branch_x, branch_y, tip_x, tip_y, 111, 150, 58)
        draw_circle(x, y, self.RADIUS, 78, 118, 47, 245, True)
        draw_circle(x, y, 5, 174, 218, 91, 255, True)