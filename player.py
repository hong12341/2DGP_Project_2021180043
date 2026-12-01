from pico2d import SDLK_a, SDLK_d, SDLK_s, SDLK_w, load_image

from game_config import WORLD_HEIGHT, WORLD_WIDTH, asset_path


class Player:
    FRAME_SIZE = 64
    FRAME_RATE = 8
    SPEED = 260
    DOWN, LEFT, RIGHT, UP = range(4)
    ATTACK_RANGE = 360
    ABILITY_IDS = (
        "laser",
        "chain_lightning",
        "ice",
        "shockwave",
        "max_health",
        "bomb",
        "shuriken",
        "magnet",
        "attack_power",
        "axe_upgrade",
        "experience_gain",
        "cooldown_reduction",
        "attack_speed",
        "move_speed",
        "attack_range",
        "revive",
        "companion",
        "curse",
        "vampirism",
    )

    def __init__(self):
        self.image = load_image(asset_path("player_directional_sheet.png"))
        self.x = WORLD_WIDTH / 2
        self.y = WORLD_HEIGHT / 2
        self.animation_time = 0.0
        self.facing_direction = self.DOWN
        self.is_moving = False
        self.health = 100
        self.max_health = 100
        self.experience = 0
        self.level = 1
        self.ability_levels = {ability_id: 0 for ability_id in self.ABILITY_IDS}
        self.axe_damage = 4
        self.axe_speed = 520
        self.axe_range = 460
        self.attack_range = self.ATTACK_RANGE
        self.attack_interval = 0.62

    def update(self, delta_time, pressed_keys):
        horizontal = int(SDLK_d in pressed_keys)
        horizontal -= int(SDLK_a in pressed_keys)
        vertical = int(SDLK_w in pressed_keys)
        vertical -= int(SDLK_s in pressed_keys)

        self.is_moving = bool(horizontal or vertical)
        if self.is_moving:
            length = (horizontal * horizontal + vertical * vertical) ** 0.5
            speed_level = self.ability_levels["move_speed"]
            move_speed = self.SPEED * (1 + speed_level * 0.12)
            self.x += horizontal / length * move_speed * delta_time
            self.y += vertical / length * move_speed * delta_time
            self.animation_time += delta_time
            if vertical:
                self.facing_direction = self.UP if vertical > 0 else self.DOWN
            else:
                self.facing_direction = self.RIGHT if horizontal > 0 else self.LEFT

        self.x = max(42, min(WORLD_WIDTH - 42, self.x))
        self.y = max(42, min(WORLD_HEIGHT - 42, self.y))

    def draw(self, camera):
        frame = int(self.animation_time * self.FRAME_RATE) % 4 if self.is_moving else 0
        source_y = self.facing_direction * self.FRAME_SIZE
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        bob = (0, 2, 0, -1)[frame] if self.is_moving else 0
        self.image.clip_draw(
            frame * self.FRAME_SIZE,
            source_y,
            self.FRAME_SIZE,
            self.FRAME_SIZE,
            screen_x,
            screen_y + bob,
            72,
            72,
        )