from PIL import Image, ImageDraw, ImageTk
from cybernet import theme

INK = theme.TEXT
PAPER = theme.BG_CARD
SHADE = "#CDD9CE"


def computer(draw, color):
    draw.polygon([(22, 16), (36, 7), (109, 7), (99, 16)], fill=SHADE, outline=INK, width=4)
    draw.polygon([(99, 16), (109, 7), (109, 74), (99, 84)], fill=SHADE, outline=INK, width=4)
    draw.rounded_rectangle((16, 14, 100, 86), 7, fill=PAPER, outline=INK, width=5)
    draw.rounded_rectangle((25, 23, 91, 69), 5, fill=color, outline=INK, width=4)
    draw.line([(34, 35), (44, 44), (34, 53)], fill=PAPER, width=5)
    draw.line([(50, 54), (69, 54)], fill=PAPER, width=4)
    draw.ellipse((82, 73, 88, 79), fill=INK)
    draw.rectangle((48, 85, 69, 93), fill=SHADE, outline=INK, width=3)
    draw.polygon([(18, 92), (96, 92), (108, 113), (7, 113)], fill=SHADE, outline=INK, width=4)
    for y in (98, 104):
        for x in range(24, 94, 10):
            draw.line((x, y, x + 6, y), fill=INK, width=3)


def server(draw, color):
    draw.polygon([(21, 18), (36, 6), (102, 6), (88, 18)], fill=SHADE, outline=INK, width=4)
    draw.polygon([(87, 17), (102, 6), (102, 100), (87, 113)], fill=color, outline=INK, width=4)
    for y in range(22, 102, 6):
        draw.line((91, y, 98, y - 6), fill=INK, width=2)
    for y in (16, 47, 78):
        draw.rounded_rectangle((15, y, 89, y + 33), 4, fill=PAPER, outline=INK, width=5)
        draw.rectangle((23, y + 10, 53, y + 22), fill=color)
        draw.ellipse((68, y + 12, 76, y + 20), fill=INK)


def router(draw, color):
    for x in (23, 97):
        draw.rounded_rectangle((x - 4, 27, x + 4, 78), 4, fill=INK)
    for radius in (11, 23, 35):
        draw.arc((60 - radius, 47 - radius, 60 + radius, 47 + radius),
                 216, 324, fill=color, width=6)
    draw.ellipse((55, 42, 65, 52), fill=INK)
    draw.polygon([(6, 80), (22, 60), (98, 60), (114, 80)], fill=SHADE, outline=INK, width=4)
    draw.rounded_rectangle((5, 77, 115, 107), 6, fill=PAPER, outline=INK, width=5)
    for x in (17, 31, 45):
        draw.ellipse((x, 88, x + 8, 96), fill=color)
    draw.rectangle((72, 87, 103, 96), fill=INK)


def firewall(draw, color):
    draw.rectangle((7, 22, 111, 101), fill=PAPER, outline=INK, width=5)
    for y in (43, 62, 81):
        draw.line((7, y, 111, y), fill=INK, width=4)
    for y in (24, 62):
        for x in (25, 60, 95):
            draw.line((x, y, x, y + 19), fill=INK, width=4)
    for y in (43, 81):
        for x in (43, 77):
            draw.line((x, y, x, y + 19), fill=INK, width=4)
    draw.polygon([(67, 40), (105, 53), (102, 85), (91, 101), (67, 116),
                  (43, 101), (32, 85), (29, 53)], fill=color, outline=INK, width=5)
    draw.line([(48, 74), (62, 88), (86, 62)], fill=PAPER, width=7, joint="curve")


def device_icon(widget, kind, color, size):
    image = Image.new("RGBA", (120, 120))
    draw = ImageDraw.Draw(image)
    if kind == "Computer":
        computer(draw, color)
    elif kind == "Server":
        server(draw, color)
    elif kind == "Router":
        router(draw, color)
    elif kind == "Firewall":
        firewall(draw, color)
    image = image.resize((size, size), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(image, master=widget)
