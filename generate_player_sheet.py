from pathlib import Path

from PIL import Image, ImageDraw


CELL = 64
SCALE = 2
FRAME_COUNT = 4
OUTPUT = Path(__file__).with_name("player_directional_sheet.png")

COLORS = {
    "outline": "#182b29",
    "deep_green": "#245444",
    "green": "#39845d",
    "light_green": "#69b477",
    "skin": "#e8b982",
    "hair": "#51372d",
    "gold": "#e7bd60",
    "boot": "#554038",
    "eye": "#172b2a",
}


def _rect(draw, origin, box, color):
    ox, oy = origin
    left, top, right, bottom = box
    draw.rectangle(
        (
            ox + left * SCALE,
            oy + top * SCALE,
            ox + (right + 1) * SCALE - 1,
            oy + (bottom + 1) * SCALE - 1,
        ),
        fill=COLORS[color],
    )


def _draw_right_facing(frame, phase):
    draw = ImageDraw.Draw(frame)
    gait = (-3, -1, 3, 1)[phase]
    left_lift = (0, -1, 0, 1)[phase]
    right_lift = -left_lift
    bob = (0, -1, 0, 1)[phase]
    origin = (0, bob * SCALE)

    _rect(draw, origin, (9 + gait, 28 + left_lift, 14 + gait, 30 + left_lift), "outline")
    _rect(draw, origin, (10 + gait, 29 + left_lift, 13 + gait, 30 + left_lift), "boot")
    _rect(draw, origin, (17 - gait, 28 + right_lift, 22 - gait, 30 + right_lift), "outline")
    _rect(draw, origin, (18 - gait, 29 + right_lift, 21 - gait, 30 + right_lift), "boot")
    _rect(draw, origin, (10, 22, 21, 28), "outline")
    _rect(draw, origin, (12, 22, 19, 27), "deep_green")
    _rect(draw, origin, (13, 23, 18, 26), "green")
    _rect(draw, origin, (14, 23, 16, 24), "gold")
    _rect(draw, origin, (8 + gait, 15, 11 + gait, 23), "outline")
    _rect(draw, origin, (9 + gait, 17, 10 + gait, 22), "green")
    _rect(draw, origin, (20 - gait, 15, 23 - gait, 22), "outline")
    _rect(draw, origin, (21 - gait, 17, 22 - gait, 21), "light_green")

    _rect(draw, origin, (12, 5, 23, 17), "outline")
    _rect(draw, origin, (14, 7, 22, 15), "hair")
    _rect(draw, origin, (15, 9, 21, 15), "skin")
    _rect(draw, origin, (15, 8, 22, 10), "hair")
    _rect(draw, origin, (21, 11, 23, 13), "skin")
    _rect(draw, origin, (20, 11, 20, 11), "eye")
    _rect(draw, origin, (12, 17, 23, 20), "outline")
    _rect(draw, origin, (13, 17, 22, 19), "gold")
    _rect(draw, origin, (11, 20, 22, 22), "deep_green")


def _draw_character(direction, phase):
    frame = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    if direction in ("right", "left"):
        _draw_right_facing(frame, phase)
        if direction == "left":
            frame = frame.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return frame

    draw = ImageDraw.Draw(frame)
    gait = (-3, -1, 3, 1)[phase]
    left_lift = (0, -1, 0, 1)[phase]
    right_lift = -left_lift
    bob = (0, -1, 0, 1)[phase]
    origin = (0, bob * SCALE)

    _rect(draw, origin, (9 + gait, 28 + left_lift, 14 + gait, 30 + left_lift), "outline")
    _rect(draw, origin, (10 + gait, 29 + left_lift, 13 + gait, 30 + left_lift), "boot")
    _rect(draw, origin, (17 - gait, 28 + right_lift, 22 - gait, 30 + right_lift), "outline")
    _rect(draw, origin, (18 - gait, 29 + right_lift, 21 - gait, 30 + right_lift), "boot")
    _rect(draw, origin, (8, 20, 23, 28), "outline")
    _rect(draw, origin, (10, 21, 21, 27), "deep_green")
    _rect(draw, origin, (12, 21, 19, 26), "green")
    _rect(draw, origin, (14, 21, 16, 25), "gold")

    if direction == "down":
        _rect(draw, origin, (7 + gait, 14, 10 + gait, 22), "outline")
        _rect(draw, origin, (8 + gait, 16, 9 + gait, 21), "light_green")
        _rect(draw, origin, (21 - gait, 14, 24 - gait, 22), "outline")
        _rect(draw, origin, (22 - gait, 16, 23 - gait, 21), "green")
        _rect(draw, origin, (10, 4, 21, 16), "outline")
        _rect(draw, origin, (12, 6, 19, 14), "hair")
        _rect(draw, origin, (12, 10, 19, 16), "skin")
        _rect(draw, origin, (12, 8, 19, 10), "hair")
        _rect(draw, origin, (13, 11, 13, 11), "eye")
        _rect(draw, origin, (18, 11, 18, 11), "eye")
        _rect(draw, origin, (9, 15, 22, 18), "gold")
    else:
        _rect(draw, origin, (7 + gait, 15, 10 + gait, 23), "outline")
        _rect(draw, origin, (8 + gait, 17, 9 + gait, 22), "green")
        _rect(draw, origin, (21 - gait, 15, 24 - gait, 23), "outline")
        _rect(draw, origin, (22 - gait, 17, 23 - gait, 22), "light_green")
        _rect(draw, origin, (8, 4, 23, 17), "outline")
        _rect(draw, origin, (10, 5, 21, 15), "deep_green")
        _rect(draw, origin, (12, 7, 19, 13), "hair")
        _rect(draw, origin, (11, 15, 20, 18), "gold")
        _rect(draw, origin, (12, 19, 19, 24), "light_green")
        _rect(draw, origin, (14, 20, 17, 22), "green")

    return frame


def main():
    sheet = Image.new("RGBA", (CELL * FRAME_COUNT, CELL * 4), (0, 0, 0, 0))
    for image_row, direction in enumerate(("up", "right", "left", "down")):
        for phase in range(FRAME_COUNT):
            sheet.alpha_composite(
                _draw_character(direction, phase),
                (phase * CELL, image_row * CELL),
            )
    sheet.save(OUTPUT)
    print(f"Created {OUTPUT.name}: {sheet.width}x{sheet.height}, 4 directions x 4 frames")


if __name__ == "__main__":
    main()