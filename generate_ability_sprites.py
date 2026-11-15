from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent


def _save_laser():
    image = Image.new("RGBA", (256, 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 2, 255, 21), fill=(31, 175, 255, 48))
    draw.rectangle((0, 6, 255, 17), fill=(43, 220, 255, 125))
    draw.rectangle((0, 9, 255, 14), fill=(196, 255, 255, 255))
    draw.rectangle((0, 10, 255, 13), fill=(255, 255, 255, 255))
    image.save(ROOT / "laser_beam.png")


def _save_bomb():
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.ellipse((4, 8, 27, 30), fill="#17292b", outline="#d9efe0", width=2)
    draw.ellipse((7, 11, 24, 27), fill="#304b4b")
    draw.ellipse((9, 13, 16, 20), fill="#71908a")
    draw.line((19, 9, 23, 4), fill="#e2bd65", width=3)
    draw.line((22, 6, 27, 4), fill="#ff964f", width=2)
    draw.point((28, 3), fill="#fff0a6")
    image.resize((64, 64), Image.Resampling.NEAREST).save(ROOT / "bomb.png")


def _save_shuriken():
    image = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    outline = "#172a2c"
    points = (
        (16, 0), (20, 10), (31, 5), (24, 16),
        (31, 27), (20, 22), (16, 32), (12, 22),
        (1, 27), (8, 16), (1, 5), (12, 10),
    )
    draw.polygon(points, fill=outline)
    draw.polygon(
        ((16, 3), (18, 12), (27, 7), (21, 16), (27, 24), (18, 20),
         (16, 29), (14, 20), (5, 24), (11, 16), (5, 7), (14, 12)),
        fill="#b8d5d3",
    )
    draw.ellipse((13, 13, 19, 19), fill="#e6c46c", outline=outline)
    image.resize((64, 64), Image.Resampling.NEAREST).save(ROOT / "shuriken.png")


def main():
    _save_laser()
    _save_bomb()
    _save_shuriken()
    print("Created laser_beam.png, bomb.png, and shuriken.png")


if __name__ == "__main__":
    main()