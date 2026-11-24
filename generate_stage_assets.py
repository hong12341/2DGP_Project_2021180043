from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parent


def save_bat():
    sheet = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        flap = (-7, 2, 8, 2)[frame]
        outline = "#20212f"
        wing = "#75518f"
        light = "#a778b5"
        draw.polygon(((32, 29), (32 + flap, 10), (12 + flap, 20), (8 + flap, 36), (27, 39)), fill=outline)
        draw.polygon(((32, 29), (32 - flap, 10), (52 - flap, 20), (56 - flap, 36), (37, 39)), fill=outline)
        draw.polygon(((31, 31), (31 + flap, 13), (15 + flap, 21), (12 + flap, 32), (28, 37)), fill=wing)
        draw.polygon(((33, 31), (33 - flap, 13), (49 - flap, 21), (52 - flap, 32), (36, 37)), fill=wing)
        draw.ellipse((23, 20, 41, 43), fill=outline)
        draw.ellipse((26, 23, 38, 40), fill=light)
        draw.polygon(((27, 24), (24, 16), (31, 23)), fill=outline)
        draw.polygon(((37, 24), (40, 16), (33, 23)), fill=outline)
        draw.rectangle((29, 28, 31, 30), fill="#f3d37a")
        draw.rectangle((35, 28, 37, 30), fill="#f3d37a")
        draw.arc((29, 31, 37, 38), 10, 170, fill="#2a1928", width=2)
        sheet.alpha_composite(image, (frame * 64, 0))
    sheet.save(ROOT / "bat_sheet.png")


def save_golem():
    sheet = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        shift = (-2, 0, 2, 0)[frame]
        draw.ellipse((9 + shift, 44, 25 + shift, 58), fill="#26382f")
        draw.ellipse((39 - shift, 44, 55 - shift, 58), fill="#26382f")
        draw.rounded_rectangle((18 + shift, 25, 46 - shift, 48), radius=6, fill="#566b61", outline="#26382f", width=3)
        draw.rectangle((22 + shift, 29, 42 - shift, 43), fill="#718078")
        draw.rounded_rectangle((5 - shift, 29, 20 + shift, 43), radius=5, fill="#6e7f75", outline="#26382f", width=3)
        draw.rounded_rectangle((44 - shift, 29, 59 + shift, 43), radius=5, fill="#6e7f75", outline="#26382f", width=3)
        draw.rounded_rectangle((17, 6, 47, 31), radius=7, fill="#6e7f75", outline="#26382f", width=3)
        draw.rectangle((21, 12, 43, 23), fill="#81918a")
        draw.rectangle((24, 16, 27, 19), fill="#82e7c1")
        draw.rectangle((37, 16, 40, 19), fill="#82e7c1")
        draw.line((24, 11, 40, 11), fill="#26382f", width=2)
        draw.polygon(((28, 6), (24, 0), (31, 7)), fill="#26382f")
        draw.polygon(((36, 6), (40, 0), (33, 7)), fill="#26382f")
        sheet.alpha_composite(image, (frame * 64, 0))
    sheet.save(ROOT / "golem_sheet.png")


def save_vampire():
    sheet = Image.new("RGBA", (384, 96), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        bob = (0, -3, 1, -1)[frame]
        cape_shift = (-2, 0, 3, 1)[frame]
        draw.polygon(((20, 88), (31, 38), (48, 31), (65, 38), (76, 88)), fill="#25172e", outline="#110e18")
        draw.polygon(((24, 82), (33, 43), (48, 35), (64, 43), (72, 82)), fill="#7a263f")
        draw.ellipse((34, 12 + bob, 62, 40 + bob), fill="#d7b69a", outline="#201521", width=3)
        draw.polygon(((31, 20 + bob), (34, 4 + bob), (48, 14 + bob), (62, 4 + bob), (65, 20 + bob)), fill="#241b2b")
        draw.rectangle((38, 24 + bob, 42, 27 + bob), fill="#d8edf2")
        draw.rectangle((54, 24 + bob, 58, 27 + bob), fill="#d8edf2")
        draw.polygon(((38, 32 + bob), (42, 36 + bob), (40, 42 + bob)), fill="#f1eee1")
        draw.polygon(((58, 32 + bob), (54, 36 + bob), (56, 42 + bob)), fill="#f1eee1")
        draw.polygon(((27, 45), (14 + cape_shift, 33), (25, 27), (36, 43)), fill="#3d1d52")
        draw.polygon(((69, 45), (82 - cape_shift, 31), (71, 27), (60, 43)), fill="#3d1d52")
        draw.polygon(((43, 37), (53, 37), (57, 50), (39, 50)), fill="#e7dfd0")
        draw.polygon(((43, 42), (53, 42), (56, 47), (40, 47)), fill="#b32950")
        sheet.alpha_composite(image, (frame * 96, 0))
    sheet.save(ROOT / "vampire_boss_sheet.png")


def save_world_tree():
    sheet = Image.new("RGBA", (384, 96), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        pulse = (0, 2, 5, 2)[frame]
        crown_shift = (0, -2, 1, 2)[frame]
        draw.ellipse((19, 62, 77, 91), fill="#26382f", outline="#17251d", width=3)
        draw.rounded_rectangle((37, 42, 59, 78), radius=10, fill="#66472f", outline="#302419", width=4)
        draw.polygon(((48, 7 + crown_shift), (31, 18 + crown_shift), (36, 35), (24, 31), (28, 47), (43, 43), (48, 57), (53, 43), (68, 47), (72, 31), (60, 35), (65, 18 + crown_shift)), fill="#244f3b", outline="#17372a")
        draw.ellipse((27 + pulse, 12 + crown_shift, 69 - pulse, 54 + crown_shift), fill="#4d8a58", outline="#17372a", width=3)
        draw.ellipse((33 + pulse, 18 + crown_shift, 63 - pulse, 48 + crown_shift), fill="#75b96d")
        draw.line((48, 21 + crown_shift, 48, 51 + crown_shift), fill="#c5dda1", width=2)
        draw.line((30, 34 + crown_shift, 66, 34 + crown_shift), fill="#c5dda1", width=2)
        draw.ellipse((43, 27 + crown_shift, 47, 31 + crown_shift), fill="#8fe0c2")
        draw.ellipse((49, 27 + crown_shift, 53, 31 + crown_shift), fill="#8fe0c2")
        draw.arc((42, 31 + crown_shift, 54, 42 + crown_shift), 15, 165, fill="#17372a", width=2)
        sheet.alpha_composite(image, (frame * 96, 0))
    sheet.save(ROOT / "world_tree_boss_sheet.png")


def main():
    save_bat()
    save_golem()
    save_vampire()
    save_world_tree()
    print("Created bat, golem, vampire boss, and world-tree boss sprites")


if __name__ == "__main__":
    main()
