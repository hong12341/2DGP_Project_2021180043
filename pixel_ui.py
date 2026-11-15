from pico2d import draw_rectangle, load_image

from game_config import asset_path
from korean_font import CELL_HEIGHT, CELL_WIDTH, COLUMNS, GLYPH_CHARS, PALETTE_COLORS, ROWS


_font_image = None
_glyph_indexes = {character: index for index, character in enumerate(GLYPH_CHARS)}


def draw_text(text, x, y, color=(246, 245, 226), scale=1, spacing=1):
    global _font_image
    if _font_image is None:
        _font_image = load_image(asset_path("korean_font.png"))

    palette_index = min(
        range(len(PALETTE_COLORS)),
        key=lambda index: sum(
            (color[channel] - PALETTE_COLORS[index][channel]) ** 2
            for channel in range(3)
        ),
    )
    glyph_width = 22 * scale
    glyph_height = 28 * scale
    for character in str(text):
        glyph_index = _glyph_indexes.get(character)
        if glyph_index is not None:
            column = glyph_index % COLUMNS
            row = glyph_index // COLUMNS
            source_x = column * CELL_WIDTH
            source_y = (len(PALETTE_COLORS) * ROWS - palette_index * ROWS - row - 1) * CELL_HEIGHT
            _font_image.clip_draw(
                source_x,
                source_y,
                CELL_WIDTH,
                CELL_HEIGHT,
                x + glyph_width / 2,
                y + glyph_height / 2,
                glyph_width,
                glyph_height,
            )
        x += glyph_width + spacing
    return x


def draw_text_center(text, center_x, y, color=(246, 245, 226), scale=1, spacing=1):
    text_width = len(str(text)) * (22 * scale + spacing) - spacing
    return draw_text(text, center_x - text_width / 2, y, color, scale, spacing)


def draw_bar(x, y, width, height, ratio, color, background=(30, 45, 37)):
    ratio = max(0.0, min(1.0, ratio))
    draw_rectangle(x, y, x + width, y + height, *background, filled=True)
    if ratio > 0:
        draw_rectangle(
            x + 2,
            y + 2,
            x + 2 + int((width - 4) * ratio),
            y + height - 2,
            *color,
            filled=True,
        )
    draw_rectangle(x, y, x + width, y + height, 195, 207, 165)