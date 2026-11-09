from game_config import SCREEN_HEIGHT, SCREEN_WIDTH, WORLD_HEIGHT, WORLD_WIDTH


class Camera:
    def __init__(self):
        self.x = 0.0
        self.y = 0.0

    def follow(self, target_x, target_y):
        self.x = max(
            0.0,
            min(WORLD_WIDTH - SCREEN_WIDTH, target_x - SCREEN_WIDTH / 2),
        )
        self.y = max(
            0.0,
            min(WORLD_HEIGHT - SCREEN_HEIGHT, target_y - SCREEN_HEIGHT / 2),
        )

    def world_to_screen(self, world_x, world_y):
        return world_x - self.x, world_y - self.y