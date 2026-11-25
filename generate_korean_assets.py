from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from korean_font import CELL_HEIGHT, CELL_WIDTH, COLUMNS, GLYPH_CHARS, PALETTE_COLORS, ROWS


ROOT = Path(__file__).resolve().parent
REGULAR_FONT = Path("C:/Windows/Fonts/malgun.ttf")
BOLD_FONT = Path("C:/Windows/Fonts/malgunbd.ttf")


def _load_font(size, bold=False):
    path = BOLD_FONT if bold and BOLD_FONT.exists() else REGULAR_FONT
    return ImageFont.truetype(str(path), size)


def _make_font_atlas():
    atlas = Image.new(
        "RGBA",
        (COLUMNS * CELL_WIDTH, len(PALETTE_COLORS) * ROWS * CELL_HEIGHT),
        (0, 0, 0, 0),
    )
    draw = ImageDraw.Draw(atlas)
    font = _load_font(38, bold=True)
    for palette_index, color in enumerate(PALETTE_COLORS):
        for glyph_index, character in enumerate(GLYPH_CHARS):
            column = glyph_index % COLUMNS
            row = glyph_index // COLUMNS
            left = column * CELL_WIDTH
            top = (palette_index * ROWS + row) * CELL_HEIGHT
            bounds = draw.textbbox((0, 0), character, font=font)
            text_width = bounds[2] - bounds[0]
            text_height = bounds[3] - bounds[1]
            draw.text(
                (
                    left + (CELL_WIDTH - text_width) / 2 - bounds[0],
                    top + (CELL_HEIGHT - text_height) / 2 - bounds[1],
                ),
                character,
                font=font,
                fill=color,
            )
    atlas.save(ROOT / "korean_font.png")


def _centered_text(draw, text, y, font, color, width=1280):
    bounds = draw.textbbox((0, 0), text, font=font)
    text_width = bounds[2] - bounds[0]
    draw.text(((width - text_width) / 2 - bounds[0], y), text, font=font, fill=color)


def _make_korean_screens():
    ivory = (247, 244, 216)
    mint = (147, 226, 178)

    title = Image.open(ROOT / "title_screen.png").convert("RGB")
    draw = ImageDraw.Draw(title)
    draw.rectangle((70, 132, 1210, 302), fill=(20, 48, 56))
    _centered_text(draw, "서바이벌 게임", 151, _load_font(76, bold=True), ivory)
    _centered_text(draw, "어둠의 숲에서 끝까지 살아남아라", 245, _load_font(30), mint)
    draw.rectangle((366, 586, 914, 652), fill=(17, 52, 41))
    _centered_text(draw, "엔터 또는 화면 클릭으로 시작", 601, _load_font(28, bold=True), (255, 220, 130))
    title.save(ROOT / "title_screen.png")

    loading = Image.open(ROOT / "loading_screen.png").convert("RGB")
    draw = ImageDraw.Draw(loading)
    draw.rectangle((115, 145, 1165, 304), fill=(20, 48, 56))
    _centered_text(draw, "어둠의 숲", 160, _load_font(58, bold=True), ivory)
    _centered_text(draw, "모험을 준비하는 중", 239, _load_font(30), mint)
    draw.rectangle((488, 637, 792, 688), fill=(17, 52, 41))
    _centered_text(draw, "숲을 불러오는 중", 645, _load_font(25, bold=True), ivory)
    loading.save(ROOT / "loading_screen.png")


def _icon_base(color):
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((3, 3, 61, 61), fill=(19, 38, 40, 240), outline=color, width=3)
    return image, draw


def _save_skill_icons():
    icons = {}

    image, draw = _icon_base((71, 218, 255))
    draw.rectangle((9, 29, 55, 35), fill=(41, 177, 235, 155))
    draw.rectangle((9, 31, 55, 33), fill=(211, 255, 255, 255))
    draw.polygon(((7, 32), (15, 25), (15, 39)), fill=(162, 255, 255, 255))
    icons["laser"] = image

    image, draw = _icon_base((82, 196, 255))
    draw.polygon(((32, 8), (38, 23), (53, 15), (43, 30), (57, 36), (40, 39), (46, 55), (32, 44), (19, 56), (24, 39), (8, 34), (24, 28), (18, 13)), fill=(80, 196, 255))
    draw.polygon(((32, 17), (36, 29), (46, 25), (39, 34), (47, 39), (35, 38), (32, 48), (28, 38), (17, 38), (26, 32), (23, 23), (31, 29)), fill=(205, 248, 255))
    icons["ice"] = image

    image, draw = _icon_base((255, 208, 103))
    for radius in (12, 21, 29):
        draw.ellipse((32 - radius, 32 - radius, 32 + radius, 32 + radius), outline=(255, 218, 118, 245), width=3)
    draw.ellipse((27, 27, 37, 37), fill=(255, 246, 198))
    icons["shockwave"] = image

    image, draw = _icon_base((255, 124, 120))
    draw.polygon(((32, 52), (11, 33), (10, 23), (16, 15), (25, 16), (32, 24), (39, 16), (49, 15), (55, 23), (53, 33)), fill=(244, 91, 103))
    draw.polygon(((20, 22), (26, 22), (32, 29), (38, 22), (45, 22), (47, 29), (32, 43), (18, 29)), fill=(255, 184, 171))
    icons["max_health"] = image

    image, draw = _icon_base((255, 168, 91))
    bomb = Image.open(ROOT / "bomb.png").convert("RGBA").resize((42, 42), Image.Resampling.NEAREST)
    image.alpha_composite(bomb, (11, 11))
    icons["bomb"] = image

    image, draw = _icon_base((192, 222, 223))
    shuriken = Image.open(ROOT / "shuriken.png").convert("RGBA").resize((45, 45), Image.Resampling.NEAREST)
    image.alpha_composite(shuriken, (9, 9))
    icons["shuriken"] = image

    image, draw = _icon_base((241, 97, 112))
    draw.arc((15, 12, 49, 52), 0, 180, fill=(247, 93, 112), width=9)
    draw.line((15, 30, 15, 43), fill=(245, 92, 111), width=9)
    draw.line((49, 30, 49, 43), fill=(73, 178, 241), width=9)
    draw.rectangle((9, 39, 21, 47), fill=(255, 220, 137))
    draw.rectangle((43, 39, 55, 47), fill=(255, 220, 137))
    icons["magnet"] = image

    image, draw = _icon_base((255, 213, 106))
    draw.polygon(((32, 9), (37, 25), (54, 18), (42, 32), (55, 45), (37, 39), (31, 56), (26, 39), (9, 46), (22, 32), (10, 19), (27, 25)), fill=(255, 208, 91))
    draw.ellipse((27, 27, 37, 37), fill=(255, 245, 199))
    icons["attack_power"] = image

    image, draw = _icon_base((195, 207, 191))
    axe = Image.open(ROOT / "axe_projectile.png").convert("RGBA").resize((45, 45), Image.Resampling.NEAREST)
    image.alpha_composite(axe, (9, 9))
    icons["axe_upgrade"] = image

    image, draw = _icon_base((109, 232, 183))
    draw.polygon(((32, 8), (41, 22), (54, 25), (44, 34), (46, 49), (32, 42), (18, 49), (20, 34), (10, 25), (23, 22)), fill=(61, 190, 143))
    draw.polygon(((32, 15), (36, 27), (46, 29), (38, 35), (40, 43), (32, 38), (24, 43), (26, 35), (19, 29), (28, 27)), fill=(167, 255, 214))
    draw.ellipse((29, 29, 35, 35), fill=(240, 255, 225))
    icons["experience_gain"] = image

    image, draw = _icon_base((112, 203, 255))
    draw.ellipse((13, 13, 51, 51), outline=(139, 221, 255), width=5)
    draw.line((32, 20, 32, 33), fill=(235, 250, 255), width=4)
    draw.line((32, 32, 42, 37), fill=(235, 250, 255), width=4)
    draw.polygon(((13, 12), (25, 13), (18, 22)), fill=(255, 218, 122))
    icons["cooldown_reduction"] = image

    image, draw = _icon_base((255, 213, 106))
    draw.polygon(((7, 17), (25, 21), (33, 31), (24, 29), (13, 36)), fill=(255, 232, 158))
    draw.polygon(((8, 29), (24, 31), (33, 38), (21, 37), (11, 45)), fill=(255, 185, 89))
    draw.polygon(((39, 23), (56, 13), (48, 29), (56, 40), (40, 34)), fill=(255, 220, 121))
    icons["attack_speed"] = image

    image, draw = _icon_base((116, 228, 172))
    draw.polygon(((11, 34), (17, 20), (30, 25), (39, 20), (54, 27),
                  (51, 41), (42, 51), (20, 51)), fill=(57, 138, 104))
    draw.polygon(((17, 35), (22, 27), (31, 31), (39, 27), (48, 32),
                  (44, 41), (24, 43)), fill=(169, 241, 183))
    draw.line((16, 16, 25, 16, 31, 21), fill=(255, 226, 130), width=4)
    draw.line((48, 15, 40, 16, 35, 21), fill=(255, 226, 130), width=4)
    icons["move_speed"] = image

    image, draw = _icon_base((255, 190, 104))
    for radius in (12, 21, 29):
        draw.ellipse((32 - radius, 32 - radius, 32 + radius, 32 + radius),
                     outline=(255, 204, 119, 220), width=2)
    draw.line((7, 32, 57, 32), fill=(255, 244, 202), width=3)
    draw.line((32, 7, 32, 57), fill=(255, 244, 202), width=3)
    draw.ellipse((26, 26, 38, 38), fill=(255, 151, 92))
    icons["attack_range"] = image

    image, draw = _icon_base((205, 182, 255))
    draw.polygon(((11, 17), (30, 13), (32, 17), (34, 13), (53, 17),
                  (53, 48), (35, 45), (32, 51), (29, 45), (11, 48)),
                 fill=(67, 55, 103), outline=(30, 25, 49))
    draw.line((32, 18, 32, 44), fill=(224, 211, 255), width=2)
    draw.line((20, 25, 28, 25), fill=(240, 228, 255), width=2)
    draw.line((36, 25, 44, 25), fill=(240, 228, 255), width=2)
    draw.polygon(((32, 28), (35, 34), (42, 35), (36, 39), (38, 45),
                  (32, 41), (26, 45), (28, 39), (22, 35), (29, 34)),
                 fill=(255, 222, 130))
    icons["revive"] = image

    image, draw = _icon_base((124, 222, 226))
    draw.ellipse((22, 10, 42, 30), fill=(232, 191, 148), outline=(34, 43, 54), width=2)
    draw.rectangle((19, 27, 45, 50), fill=(52, 126, 146), outline=(29, 42, 52), width=2)
    draw.rectangle((17, 49, 26, 56), fill=(36, 43, 51))
    draw.rectangle((38, 49, 47, 56), fill=(36, 43, 51))
    draw.line((40, 32, 55, 26), fill=(48, 52, 57), width=4)
    draw.rectangle((49, 22, 58, 26), fill=(230, 198, 111))
    draw.point((60, 24), fill=(255, 242, 174))
    icons["companion"] = image

    image, draw = _icon_base((168, 119, 214))
    draw.ellipse((14, 14, 50, 50), fill=(76, 53, 105), outline=(29, 23, 45), width=3)
    draw.ellipse((21, 24, 28, 32), fill=(232, 111, 190))
    draw.ellipse((36, 24, 43, 32), fill=(232, 111, 190))
    draw.polygon(((21, 37), (25, 34), (29, 39), (35, 39), (39, 34),
                  (44, 38), (40, 46), (25, 46)), fill=(38, 27, 55))
    for index in range(3):
        draw.line((17 + index * 6, 12, 9 + index * 6, 5), fill=(194, 139, 232), width=2)
    icons["curse"] = image

    image, draw = _icon_base((244, 90, 112))
    draw.polygon(((32, 8), (40, 22), (54, 31), (48, 47), (32, 57),
                  (16, 47), (10, 31), (24, 22)), fill=(150, 25, 54))
    draw.polygon(((32, 15), (37, 29), (32, 39), (27, 29)), fill=(255, 112, 132))
    draw.ellipse((22, 40, 29, 47), fill=(255, 206, 214))
    draw.ellipse((35, 40, 42, 47), fill=(255, 206, 214))
    icons["vampirism"] = image

    image, draw = _icon_base((169, 117, 230))
    draw.ellipse((9, 9, 55, 55), fill=(47, 29, 70), outline=(219, 171, 255), width=2)
    draw.ellipse((18, 18, 46, 46), fill=(12, 10, 20))
    for angle_points in (((7, 17), (22, 24), (28, 28)),
                         ((57, 18), (43, 24), (36, 29)),
                         ((18, 58), (25, 43), (30, 37)),
                         ((47, 57), (39, 42), (35, 36))):
        draw.line(angle_points, fill=(204, 142, 255), width=3)
    draw.ellipse((27, 27, 37, 37), fill=(119, 73, 173))
    icons["black_hole"] = image

    for ability_id, icon in icons.items():
        icon.save(ROOT / f"skill_{ability_id}.png")


def main():
    _make_font_atlas()
    _make_korean_screens()
    _save_skill_icons()
    print("Korean font atlas, screens, and nineteen skill icons created")


if __name__ == "__main__":
    main()