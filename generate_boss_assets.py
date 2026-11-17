from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent
SCALE = 3


def _draw_king_frame(phase):
    image = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    bob = (0, -2, 0, 2)[phase]
    outline = "#172b2a"
    dark = "#28705c"
    body = "#4bb889"
    light = "#9ae39c"
    crown = "#f1c95d"
    draw.ellipse((9, 35 + bob, 87, 88 + bob), fill=outline)
    draw.ellipse((14, 38 + bob, 82, 83 + bob), fill=dark)
    draw.ellipse((20, 42 + bob, 76, 80 + bob), fill=body)
    draw.ellipse((28, 46 + bob, 48, 61 + bob), fill=light)
    draw.polygon(((22, 42 + bob), (28, 17 + bob), (38, 29 + bob), (48, 12 + bob),
                  (58, 29 + bob), (70, 17 + bob), (74, 43 + bob)), fill=outline)
    draw.polygon(((27, 40 + bob), (31, 23 + bob), (39, 34 + bob), (48, 18 + bob),
                  (57, 34 + bob), (67, 23 + bob), (69, 40 + bob)), fill=crown)
    draw.rectangle((39, 31 + bob, 57, 38 + bob), fill="#ffe89a")
    draw.ellipse((29, 55 + bob, 38, 66 + bob), fill="#fff4c4")
    draw.ellipse((58, 55 + bob, 67, 66 + bob), fill="#fff4c4")
    draw.rectangle((33, 59 + bob, 37, 65 + bob), fill="#8a3c53")
    draw.rectangle((59, 59 + bob, 63, 65 + bob), fill="#8a3c53")
    draw.arc((39, 61 + bob, 57, 75 + bob), 15, 165, fill=outline, width=3)
    return image


def _save_king():
    sheet = Image.new("RGBA", (384, 96), (0, 0, 0, 0))
    for phase in range(4):
        sheet.alpha_composite(_draw_king_frame(phase), (phase * 96, 0))
    sheet.save(ROOT / "slime_king_sheet.png")


def _save_health_drop():
    image = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((3, 3, 45, 45), fill="#1a3530", outline="#f4d36d", width=3)
    draw.rounded_rectangle((14, 10, 34, 39), radius=5, fill="#f06469", outline="#ffd89a", width=2)
    draw.rectangle((20, 7, 28, 13), fill="#c9e8bf")
    draw.rectangle((22, 17, 26, 33), fill="#fff4c4")
    draw.rectangle((17, 22, 31, 28), fill="#fff4c4")
    image.resize((64, 64), Image.Resampling.NEAREST).save(ROOT / "health_drop.png")


def _save_experience_vacuum():
    image = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((3, 3, 45, 45), fill="#192f3b", outline="#82e9ff", width=3)
    draw.ellipse((12, 12, 36, 36), outline="#b4f7ff", width=3)
    draw.polygon(((24, 7), (29, 21), (41, 24), (29, 27), (24, 41), (19, 27), (7, 24), (19, 21)), fill="#6ee8f5")
    draw.ellipse((21, 21, 27, 27), fill="#fff5bd")
    image.resize((64, 64), Image.Resampling.NEAREST).save(ROOT / "experience_vacuum.png")


def _save_supply_chest():
    image = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((4, 12, 44, 40), radius=5, fill="#704931", outline="#172b2a", width=3)
    draw.arc((5, 6, 43, 29), 180, 360, fill="#c68a4a", width=7)
    draw.line((8, 24, 40, 24), fill="#e2b45e", width=3)
    draw.rectangle((21, 21, 27, 30), fill="#f2d579")
    draw.rectangle((22, 23, 26, 27), fill="#6d4930")
    image.resize((64, 64), Image.Resampling.NEAREST).save(ROOT / "supply_chest.png")


def main():
    _save_king()
    _save_health_drop()
    _save_experience_vacuum()
    _save_supply_chest()
    print("Created boss and chest item sprites")


if __name__ == "__main__":
    main()