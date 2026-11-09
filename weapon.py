import math

from pico2d import draw_line


class AxeProjectile:
    SPEED = 520
    MAX_DISTANCE = 460
    DAMAGE = 2

    def __init__(self, x, y, target_x, target_y):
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
        self.rotation += delta_time * 16
        return self.distance_travelled < self.MAX_DISTANCE

    def draw(self, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        angle = math.atan2(self.direction_y, self.direction_x) + self.rotation
        direction_x = math.cos(angle)
        direction_y = math.sin(angle)
        side_x = -direction_y
        side_y = direction_x

        handle_start = (screen_x - direction_x * 13, screen_y - direction_y * 13)
        handle_end = (screen_x + direction_x * 7, screen_y + direction_y * 7)
        draw_line(*handle_start, *handle_end, 42, 30, 24)
        draw_line(*handle_start, *handle_end, 181, 117, 58)

        blade_base_x = screen_x + direction_x * 3
        blade_base_y = screen_y + direction_y * 3
        blade_tip_x = screen_x + direction_x * 15
        blade_tip_y = screen_y + direction_y * 15
        for side in (-1, 1):
            edge_x = blade_base_x + side_x * side * 9
            edge_y = blade_base_y + side_y * side * 9
            draw_line(edge_x, edge_y, blade_tip_x, blade_tip_y, 34, 52, 48)
        draw_line(
            blade_base_x - side_x * 5,
            blade_base_y - side_y * 5,
            blade_tip_x,
            blade_tip_y,
            217,
            235,
            204,
        )