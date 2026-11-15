from pico2d import draw_rectangle


class ExperienceOrb:
    PICKUP_RADIUS = 34

    def __init__(self, x, y, value=1):
        self.x = x
        self.y = y
        self.value = value
        self.animation_time = 0.0

    def update(self, delta_time, target_x=None, target_y=None, pull_speed=0.0):
        self.animation_time += delta_time
        if target_x is None or target_y is None or pull_speed <= 0:
            return

        dx = target_x - self.x
        dy = target_y - self.y
        distance = (dx * dx + dy * dy) ** 0.5
        if distance <= 1:
            self.x = target_x
            self.y = target_y
            return

        travel = min(distance, pull_speed * delta_time)
        self.x += dx / distance * travel
        self.y += dy / distance * travel

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        pulse = int(self.animation_time * 8) % 2
        center_x = int(screen_x)
        center_y = int(screen_y)
        row_widths = (4, 8, 12, 16, 12, 8, 4)
        colors = (
            (220, 255, 224),
            (150, 255, 221),
            (92, 238, 199),
            (53, 190, 163),
            (42, 157, 145),
            (61, 204, 174),
            (190, 255, 224),
        )
        for row, (width, color) in enumerate(zip(row_widths, colors)):
            y = center_y + (row - 3) * 2
            width += pulse if row in (1, 5) else 0
            draw_rectangle(
                center_x - width // 2,
                y,
                center_x + width // 2,
                y + 1,
                *color,
                filled=True,
            )