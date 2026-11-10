from pathlib import Path

from PIL import Image, ImageDraw


SCALE = 2
OUTPUT = Path(__file__).with_name("axe_projectile.png")


def main():
    sprite = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(sprite)

    outline = "#192c2b"
    draw.line((4, 18, 24, 18), fill=outline, width=6)
    draw.line((5, 17, 22, 17), fill="#8b5937", width=3)
    draw.line((6, 16, 20, 16), fill="#d49a59", width=1)
    draw.rectangle((8, 15, 10, 21), fill="#e6bd68")
    draw.rectangle((8, 16, 9, 20), fill="#f2d985")

    head_outline = (
        (18, 13), (22, 11), (24, 5), (28, 3), (31, 5),
        (30, 10), (27, 16), (30, 20), (28, 25), (24, 25),
        (21, 21), (18, 20),
    )
    draw.polygon(head_outline, fill=outline)
    draw.polygon(
        ((21, 13), (24, 11), (26, 6), (29, 5), (29, 9), (26, 15), (24, 19), (22, 18)),
        fill="#91aaa5",
    )
    draw.polygon(((26, 6), (29, 5), (29, 9), (26, 14), (25, 12)), fill="#e1eee0")
    draw.polygon(((24, 18), (27, 16), (29, 20), (27, 23), (24, 22)), fill="#667f7b")
    draw.rectangle((20, 13, 23, 16), fill="#d49a59")

    sprite = sprite.resize((32 * SCALE, 32 * SCALE), Image.Resampling.NEAREST)
    sprite.save(OUTPUT)
    print(f"Created {OUTPUT.name}: {sprite.width}x{sprite.height}")


if __name__ == "__main__":
    main()