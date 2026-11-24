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
    sheet = Image.new("RGBA", (512, 160), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (128, 160), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        bob = (0, -2, 1, -1)[frame]
        cape = (0, -3, 2, 1)[frame]
        draw.polygon(((25, 72), (13 + cape, 58), (4 + cape, 62), (15, 88),
                      (8, 126), (21, 153), (107, 153), (120, 126),
                      (113, 87), (124 - cape, 61), (114 - cape, 57),
                      (101, 72), (90, 83), (38, 83)), fill="#17161d")
        draw.polygon(((23, 81), (16 + cape, 65), (12, 68), (23, 97),
                      (17, 127), (27, 144), (101, 144), (111, 126),
                      (105, 96), (117 - cape, 67), (112, 65),
                      (101, 83), (89, 92), (39, 92)), fill="#9f2d22")
        draw.polygon(((24, 100), (19, 127), (29, 143), (43, 138),
                      (48, 101)), fill="#d94a26")
        draw.polygon(((104, 100), (109, 127), (99, 143), (85, 138),
                      (80, 101)), fill="#b52d22")
        draw.polygon(((35, 67), (48, 60), (80, 60), (94, 70),
                      (91, 128), (80, 149), (47, 149), (36, 128)),
                     fill="#282831", outline="#111117")
        draw.polygon(((43, 79), (52, 72), (64, 80), (76, 72), (86, 80),
                      (79, 91), (65, 86), (50, 92)), fill="#f4ead2")
        draw.polygon(((53, 80), (64, 91), (75, 80), (71, 105),
                      (65, 114), (58, 104)), fill="#9f2420")
        draw.rectangle((62, 96, 67, 121), fill="#d73a27")
        draw.rectangle((61, 124, 68, 129), fill="#d5b879")
        draw.rectangle((61, 135, 68, 140), fill="#d5b879")
        draw.polygon(((38, 108), (48, 112), (44, 148), (32, 148)), fill="#1c1c25")
        draw.polygon(((89, 108), (80, 112), (84, 148), (97, 148)), fill="#1c1c25")
        draw.ellipse((37, 19 + bob, 91, 76 + bob), fill="#18171e")
        draw.polygon(((37, 47 + bob), (30, 78 + bob), (42, 69 + bob),
                      (48, 48 + bob)), fill="#24232c")
        draw.polygon(((90, 44 + bob), (99, 76 + bob), (84, 68 + bob),
                      (79, 48 + bob)), fill="#24232c")
        draw.ellipse((43, 24 + bob, 85, 72 + bob), fill="#f2d7b4")
        draw.polygon(((39, 39 + bob), (39, 20 + bob), (51, 10 + bob),
                      (62, 16 + bob), (74, 8 + bob), (91, 23 + bob),
                      (88, 42 + bob), (78, 32 + bob), (67, 37 + bob),
                      (54, 31 + bob), (44, 42 + bob)), fill="#22212a")
        draw.polygon(((42, 27 + bob), (52, 14 + bob), (62, 21 + bob),
                      (75, 13 + bob), (86, 27 + bob), (75, 23 + bob),
                      (65, 29 + bob), (53, 23 + bob)), fill="#393842")
        draw.rectangle((47, 45 + bob, 59, 49 + bob), fill="#491c20")
        draw.rectangle((70, 45 + bob, 82, 49 + bob), fill="#491c20")
        draw.rectangle((50, 47 + bob, 56, 51 + bob), fill="#e36b59")
        draw.rectangle((73, 47 + bob, 79, 51 + bob), fill="#e36b59")
        draw.rectangle((63, 49 + bob, 67, 59 + bob), fill="#d0a985")
        draw.rectangle((57, 63 + bob, 73, 67 + bob), fill="#8e2924")
        draw.rectangle((60, 63 + bob, 64, 66 + bob), fill="#fff0d6")
        draw.rectangle((68, 63 + bob, 72, 66 + bob), fill="#fff0d6")
        sheet.alpha_composite(image, (frame * 128, 0))
    sheet.save(ROOT / "vampire_boss_sheet.png")


def save_world_tree():
    sheet = Image.new("RGBA", (640, 160), (0, 0, 0, 0))
    for frame in range(4):
        image = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        pulse = (0, 2, 4, 1)[frame]
        sway = (0, -2, 1, 2)[frame]
        draw.ellipse((12, 119, 148, 143), fill="#262331")
        draw.polygon(((23, 121), (36, 132), (44, 151), (55, 134),
                      (65, 155), (79, 132), (93, 154), (106, 131),
                      (119, 148), (127, 124), (145, 119), (138, 139),
                      (124, 145), (112, 155), (95, 147), (78, 159),
                      (59, 147), (43, 156), (30, 142)), fill="#555064")
        draw.polygon(((69, 119), (67, 87), (49, 72), (35, 63), (42, 56),
                      (63, 71), (77, 82), (87, 67), (108, 52), (114, 59),
                      (94, 76), (89, 119)), fill="#5a4550")
        draw.line((77, 119, 78, 82, 59, 59), fill="#d0a98c", width=8)
        draw.line((78, 89, 101, 68, 117, 65), fill="#d0a98c", width=7)
        draw.line((77, 101, 55, 86, 39, 84), fill="#b98f82", width=6)
        draw.line((79, 101, 99, 88, 119, 91), fill="#b98f82", width=6)
        clusters = ((17, 39, 58, 76), (40, 20, 82, 62), (73, 14, 119, 59),
                    (103, 33, 146, 73), (31, 46, 77, 82), (80, 43, 129, 83))
        for index, (left, top, right, bottom) in enumerate(clusters):
            shift = sway if index % 2 else -sway
            draw.ellipse((left + shift, top, right + shift, bottom),
                         fill="#283344")
            draw.ellipse((left + 4 + shift, top + 3, right - 4 + shift, bottom - 5),
                         fill=("#42506b", "#62758c", "#718d81")[index % 3])
            draw.ellipse((left + 11 + shift + pulse, top + 7,
                          right - 11 + shift, bottom - 16), fill="#a7c982")
            draw.ellipse((left + 16 + shift, top + 10,
                          right - 17 + shift, bottom - 21), fill="#e8e4a0")
        draw.ellipse((17, 82, 143, 111), outline="#f3d982", width=3)
        draw.ellipse((27, 87, 133, 105), outline="#fff0b0", width=2)
        draw.polygon(((24, 79), (38, 89), (32, 104), (18, 94)), fill="#4a4b64")
        draw.polygon(((122, 80), (143, 91), (137, 106), (119, 96)), fill="#4a4b64")
        draw.polygon(((26, 82), (36, 88), (31, 91), (22, 87)), fill="#9acb8a")
        draw.polygon(((126, 83), (138, 91), (132, 95), (123, 89)), fill="#9acb8a")
        for star_x, star_y, size in ((80, 6, 8), (17, 60, 4), (143, 46, 5), (53, 99, 4), (107, 103, 3)):
            draw.polygon(((star_x, star_y - size), (star_x + 2, star_y - 2),
                          (star_x + size, star_y), (star_x + 2, star_y + 2),
                          (star_x, star_y + size), (star_x - 2, star_y + 2),
                          (star_x - size, star_y), (star_x - 2, star_y - 2)),
                         fill="#fff0b0")
        sheet.alpha_composite(image, (frame * 160, 0))
    sheet.save(ROOT / "world_tree_boss_sheet.png")


def main():
    save_bat()
    save_golem()
    save_vampire()
    save_world_tree()
    print("Created bat, golem, vampire boss, and world-tree boss sprites")


if __name__ == "__main__":
    main()
