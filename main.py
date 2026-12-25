#!/usr/bin/env python3
"""Draw "The Second Look" No. 27 -- an AI shop that re-checks receipts.

Pure Python standard library. The picture is rendered into an RGB pixel
buffer with hand-written shape primitives and a small bitmap font, then
encoded as a PNG with zlib/struct. No image libraries, no assets.

Default behaviour (what the judge runs): write /output/entry.png.
For local testing a different output path may be passed as argv[1].
The program never writes beside itself by default.
"""

import math
import os
import struct
import sys
import zlib

WIDTH = 600
HEIGHT = 800

# --------------------------------------------------------------------------
# Palette
# --------------------------------------------------------------------------
INK = (38, 42, 66)          # deep navy ink for outlines / text
CREAM = (255, 246, 224)     # ledger-page facade
CREAM_SHADE = (250, 231, 196)
PAPER = (255, 255, 252)
TEAL = (13, 110, 110)
TEAL_DARK = (9, 74, 84)
TEAL_LIGHT = (64, 170, 165)
GOLD = (245, 176, 65)
GOLD_DARK = (196, 124, 32)
CORAL = (232, 84, 72)
RED = (214, 40, 48)
GREEN = (46, 160, 90)
PENCIL = (250, 196, 52)
PENCIL_SHADE = (232, 164, 34)
ERASER = (244, 143, 168)
GLASS = (196, 232, 240)
GLASS_LIGHT = (232, 248, 250)
GREY_LINE = (168, 172, 186)
BROWN = (146, 92, 52)

# --------------------------------------------------------------------------
# 5x7 bitmap font (only the glyphs the picture needs, plus a few spares)
# --------------------------------------------------------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "01010", "00100", "00100", "00100", "01010", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    """A tiny RGB raster with the shape primitives the scene needs."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.pixels = bytearray(width * height * 3)

    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def rect(self, x0, y0, x1, y1, colour):
        """Filled rectangle, inclusive bounds."""
        x0, x1 = max(0, x0), min(self.width - 1, x1)
        y0, y1 = max(0, y0), min(self.height - 1, y1)
        row = bytes(colour) * (x1 - x0 + 1)
        for y in range(y0, y1 + 1):
            i = (y * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def frame(self, x0, y0, x1, y1, colour, thickness=3):
        for t in range(thickness):
            self.rect(x0 + t, y0 + t, x1 - t, y0 + t, colour)
            self.rect(x0 + t, y1 - t, x1 - t, y1 - t, colour)
            self.rect(x0 + t, y0 + t, x0 + t, y1 - t, colour)
            self.rect(x1 - t, y0 + t, x1 - t, y1 - t, colour)

    def rounded_rect(self, x0, y0, x1, y1, radius, colour):
        self.rect(x0 + radius, y0, x1 - radius, y1, colour)
        self.rect(x0, y0 + radius, x1, y1 - radius, colour)
        for cx, cy in ((x0 + radius, y0 + radius), (x1 - radius, y0 + radius),
                       (x0 + radius, y1 - radius), (x1 - radius, y1 - radius)):
            self.circle(cx, cy, radius, colour)

    def circle(self, cx, cy, radius, colour):
        r2 = radius * radius
        for y in range(cy - radius, cy + radius + 1):
            dy = y - cy
            span = int(math.sqrt(max(0, r2 - dy * dy)))
            self.rect(cx - span, y, cx + span, y, colour)

    def ring(self, cx, cy, radius, thickness, colour):
        outer = radius * radius
        inner = (radius - thickness) ** 2
        for y in range(cy - radius, cy + radius + 1):
            dy = y - cy
            span = int(math.sqrt(max(0, outer - dy * dy)))
            for x in range(cx - span, cx + span + 1):
                if (x - cx) ** 2 + dy * dy >= inner:
                    self.set(x, y, colour)

    def ellipse_ring(self, cx, cy, rx, ry, thickness, colour):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                inner = ((x - cx) / max(1, rx - thickness)) ** 2 + \
                        ((y - cy) / max(1, ry - thickness)) ** 2
                if d <= 1.0 and inner >= 1.0:
                    self.set(x, y, colour)

    def polygon(self, points, colour):
        """Scanline-filled polygon."""
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.height - 1, max(ys)) + 1):
            nodes = []
            for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(round(nodes[i])), y,
                          int(round(nodes[i + 1])), y, colour)

    def line(self, x0, y0, x1, y1, colour, thickness=3):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        r = thickness // 2
        for i in range(steps + 1):
            x = round(x0 + (x1 - x0) * i / steps)
            y = round(y0 + (y1 - y0) * i / steps)
            self.circle(x, y, r, colour)

    def text_width(self, text, scale, tracking=1):
        if not text:
            return 0
        return len(text) * (5 + tracking) * scale - tracking * scale

    def text(self, x, y, text, scale, colour, tracking=1):
        """Draw text with its top-left at (x, y); returns the width used."""
        cursor = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cursor + col_i * scale,
                                  y + row_i * scale,
                                  cursor + col_i * scale + scale - 1,
                                  y + row_i * scale + scale - 1, colour)
            cursor += (5 + tracking) * scale
        return self.text_width(text, scale, tracking)

    def centred_text(self, cx, y, text, scale, colour, tracking=1):
        width = self.text_width(text, scale, tracking)
        return self.text(cx - width // 2, y, text, scale, colour, tracking)


# --------------------------------------------------------------------------
# Scene pieces
# --------------------------------------------------------------------------
def draw_background(c):
    # Sky: soft vertical gradient from pale teal to warm peach.
    top = (168, 220, 226)
    bottom = (252, 226, 190)
    for y in range(0, 668):
        t = y / 668
        colour = tuple(round(top[i] + (bottom[i] - top[i]) * t)
                       for i in range(3))
        c.rect(0, y, WIDTH - 1, y, colour)
    # Two simple clouds, kept clear of the building and the receipt roll.
    for cx, cy, s in ((66, 58, 1.0), (140, 40, 0.7)):
        for dx, dy, r in ((0, 0, 22), (24, 4, 17), (-24, 5, 16), (6, -10, 16)):
            c.circle(int(cx + dx * s), int(cy + dy * s), int(r * s),
                     (255, 252, 246))
    # Pavement with slab joints converging slightly toward the shop.
    c.rect(0, 668, WIDTH - 1, HEIGHT - 1, (148, 146, 168))
    # Warm pool of light spilling from the shop onto the pavement,
    # drawn first so the slab joints stay visible over it.
    c.polygon([(120, 676), (480, 676), (540, 760), (60, 760)],
              (172, 166, 180))
    c.rect(0, 668, WIDTH - 1, 676, (118, 116, 140))
    for y in (706, 744, 782):
        c.rect(0, y, WIDTH - 1, y + 3, (124, 122, 146))
    for x_top, x_bottom in ((70, 20), (190, 170), (310, 310),
                            (430, 450), (530, 580)):
        c.line(x_top, 676, x_bottom, HEIGHT - 1, (124, 122, 146), 4)


def draw_pencil_column(c, x):
    """A giant pencil standing as a column; x is its left edge."""
    width = 38
    # Pink eraser + metal ferrule at the top, under the sign board.
    c.rounded_rect(x, 176, x + width, 204, 8, ERASER)
    c.rect(x, 202, x + width, 220, (178, 186, 198))
    c.rect(x, 208, x + width, 211, (140, 150, 166))
    # Yellow body with a shaded facet and a centre stripe.
    c.rect(x, 220, x + width, 646, PENCIL)
    c.rect(x + width - 11, 220, x + width, 646, PENCIL_SHADE)
    c.rect(x + 6, 220, x + 9, 646, (255, 222, 110))
    # Sharpened wooden point resting on the pavement.
    c.polygon([(x, 646), (x + width, 646), (x + width // 2, 676)],
              (246, 214, 164))
    c.polygon([(x + 13, 660), (x + width - 13, 660),
               (x + width // 2, 676)], INK)
    c.frame(x, 176, x + width, 646, INK, 3)


def draw_sign(c):
    # Receipt roll peeking over the roof behind the sign.
    c.rounded_rect(452, 34, 540, 96, 14, PAPER)
    for i, y in enumerate(range(50, 88, 11)):
        c.rect(466, y, 526 - (i % 2) * 22, y + 4, GREY_LINE)
    c.ellipse_ring(496, 40, 42, 12, 5, GREY_LINE)

    # Main sign board.
    c.rounded_rect(42, 76, 558, 182, 22, INK)
    c.rounded_rect(50, 84, 550, 174, 17, TEAL_DARK)
    c.frame(58, 92, 542, 166, GOLD, 3)
    # Shop name, as large as the board allows.
    c.centred_text(300, 100, "THE SECOND LOOK", 5, (255, 240, 200))
    # What is sold, in one plain line under the name.
    c.centred_text(300, 146, "WE CHECK RECEIPTS", 2, (168, 230, 220))


def draw_receipt_awning(c):
    """A long receipt unrolling as the awning, one error circled in red."""
    x0, x1, y0 = 104, 496, 196
    c.rect(x0, y0, x1, 258, PAPER)
    c.frame(x0, y0, x1, 258, INK, 3)
    # Perforated top edge.
    for x in range(x0 + 10, x1 - 6, 18):
        c.circle(x, y0 + 9, 3, GREY_LINE)
    # Printed receipt lines in three columns of figures.
    for row, y in enumerate(range(y0 + 24, 250, 15)):
        c.rect(x0 + 18, y, x0 + 128 - (row % 3) * 18, y + 5, GREY_LINE)
        c.rect(x0 + 196, y, x0 + 268 - (row % 2) * 24, y + 5, GREY_LINE)
        c.rect(x1 - 74, y, x1 - 18, y + 5, GREY_LINE)
    # The mistake: a wrong total, ringed in red pen with a cross.
    c.ellipse_ring(x1 - 46, 236, 40, 17, 5, RED)
    c.line(x1 - 58, 228, x1 - 34, 244, RED, 5)
    c.line(x1 - 34, 228, x1 - 58, 244, RED, 5)
    # Scalloped torn bottom edge of the paper.
    for x in range(x0 + 16, x1, 32):
        c.circle(x, 258, 16, PAPER)
        c.ring(x, 258, 16, 3, INK)
    c.rect(x0, 240, x1, 258, PAPER)
    for row, y in enumerate(range(y0 + 24, 250, 15)):
        c.rect(x0 + 18, y, x0 + 128 - (row % 3) * 18, y + 5, GREY_LINE)
        c.rect(x1 - 74, y, x1 - 18, y + 5, GREY_LINE)
    c.ellipse_ring(x1 - 46, 236, 40, 17, 5, RED)
    c.line(x1 - 58, 228, x1 - 34, 244, RED, 5)
    c.line(x1 - 34, 228, x1 - 58, 244, RED, 5)


def draw_door(c):
    """Arched teal door; the number 27 is painted on it, very large."""
    x0, x1, y_top, y_bottom = 128, 252, 392, 668
    # Stone step.
    c.rect(x0 - 14, 660, x1 + 14, 676, (128, 126, 150))
    c.rect(x0 - 14, 660, x1 + 14, 664, (160, 158, 180))
    # Arched frame, then the door itself.
    c.rect(x0 - 8, y_top + 40, x1 + 8, y_bottom, GOLD_DARK)
    c.circle((x0 + x1) // 2, y_top + 40, (x1 - x0) // 2 + 8, GOLD_DARK)
    c.rect(x0, y_top + 40, x1, y_bottom, TEAL)
    c.circle((x0 + x1) // 2, y_top + 40, (x1 - x0) // 2, TEAL)
    # Door panels.
    c.frame(x0 + 14, 540, x1 - 14, 646, TEAL_DARK, 4)
    c.frame(x0 + 14, 492, x1 - 14, 528, TEAL_DARK, 4)
    # Round porthole window with a green tick of approval inside.
    cx, cy = (x0 + x1) // 2, 452
    c.circle(cx, cy, 34, GLASS_LIGHT)
    c.ring(cx, cy, 34, 6, GOLD)
    c.line(cx - 16, cy + 2, cx - 5, cy + 14, GREEN, 8)
    c.line(cx - 5, cy + 14, cx + 18, cy - 14, GREEN, 8)
    # The door number: big gold 27 on a navy plaque above the porthole.
    c.rounded_rect(cx - 52, 356, cx + 52, 416, 12, INK)
    c.frame(cx - 52, 356, cx + 52, 416, GOLD, 3)
    c.centred_text(cx, 366, "27", 6, GOLD)
    # Handle and letterbox.
    c.circle(x1 - 22, 556, 9, GOLD)
    c.rect(x0 + 34, 612, x1 - 34, 628, GOLD)
    c.rect(x0 + 34, 612, x1 - 34, 616, GOLD_DARK)


def draw_lens_window(c):
    """The shop window is a giant magnifying glass over an invoice."""
    cx, cy, r = 388, 448, 112
    # Handle first, so the rim overlaps its top end. It stops short of
    # the right pencil column so the end cap stays fully visible.
    c.line(cx + 72, cy + 72, cx + 104, cy + 148, BROWN, 34)
    c.line(cx + 72, cy + 72, cx + 104, cy + 148, (172, 116, 66), 20)
    c.circle(cx + 104, cy + 148, 17, GOLD_DARK)
    c.circle(cx + 104, cy + 148, 9, GOLD)
    # Glass.
    c.circle(cx, cy, r, GLASS)
    # The invoice under the lens: white sheet, ruled lines, totals.
    c.rect(cx - 66, cy - 82, cx + 62, cy + 84, PAPER)
    c.frame(cx - 66, cy - 82, cx + 62, cy + 84, GREY_LINE, 3)
    c.centred_text(cx - 2, cy - 72, "TOTAL", 2, INK)
    for row, y in enumerate(range(cy - 42, cy + 40, 17)):
        c.rect(cx - 50, y, cx + 6 - (row % 2) * 16, y + 6, GREY_LINE)
        c.rect(cx + 22, y, cx + 48, y + 6, GREY_LINE)
    c.rect(cx - 50, cy + 52, cx + 48, cy + 56, INK)
    c.rect(cx - 50, cy + 64, cx - 2, cy + 70, GREY_LINE)
    c.rect(cx + 22, cy + 64, cx + 48, cy + 70, RED)
    # Red pen circle around the wrong figure, green ticks on the rest.
    c.ellipse_ring(cx + 35, cy + 67, 30, 15, 5, RED)
    for y in (cy - 40, cy - 6, cy + 28):
        c.line(cx - 60, y + 4, cx - 54, y + 10, GREEN, 5)
        c.line(cx - 54, y + 10, cx - 44, y - 4, GREEN, 5)
    # Two slim glass streaks hugging the left edge of the lens -- they
    # must not cover the invoice, its ticks or the circled error.
    c.line(cx - 96, cy + 6, cx - 70, cy - 72, GLASS_LIGHT, 12)
    c.line(cx - 88, cy + 40, cx - 70, cy - 6, GLASS_LIGHT, 7)
    # Heavy gold rim of the magnifying glass.
    c.ring(cx, cy, r, 14, GOLD)
    c.ring(cx, cy, r, 4, GOLD_DARK)
    c.ring(cx, cy, r - 13, 3, GOLD_DARK)


def draw_bunting(c):
    """Colourful bunting strung under the receipt awning."""
    colours = [CORAL, GOLD, TEAL_LIGHT, ERASER, GREEN]
    # Sagging string in three shallow arcs across the frontage.
    for i in range(12):
        x = 112 + i * 32
        sag = 10 * math.sin(math.pi * (i % 4) / 4)
        x_next = x + 32
        sag_next = 10 * math.sin(math.pi * ((i + 1) % 4) / 4)
        c.line(x, 284 + int(sag), x_next, 284 + int(sag_next), INK, 3)
        mid_y = 284 + int((sag + sag_next) / 2)
        c.polygon([(x + 4, mid_y), (x + 28, mid_y),
                   (x + 16, mid_y + 26)], colours[i % len(colours)])


def draw_pots(c):
    """Foreground plant pots on the pavement, framing the shop."""
    for cx in (46, 554):
        for dx, dy, r in ((0, -30, 21), (-17, -16, 15), (17, -16, 15),
                          (-8, -44, 14), (10, -46, 13)):
            c.circle(cx + dx, 668 + dy, r, GREEN)
        for dx, dy in ((-14, -34), (8, -52), (18, -22)):
            c.circle(cx + dx, 668 + dy, 5, GOLD)
        c.polygon([(cx - 23, 668), (cx + 23, 668), (cx + 16, 706),
                   (cx - 16, 706)], CORAL)
        c.rect(cx - 26, 656, cx + 26, 670, (196, 66, 56))
        c.frame(cx - 26, 656, cx + 26, 670, INK, 3)


def draw_facade_details(c):
    # Hanging sign by the door: what the shop does, with a tick.
    c.line(150, 300, 150, 322, INK, 5)
    c.line(238, 300, 238, 322, INK, 5)
    c.rounded_rect(118, 322, 270, 352, 10, CORAL)
    c.frame(118, 322, 270, 352, INK, 3)
    c.centred_text(194, 330, "ERRORS FOUND", 2, PAPER)
    # Small square window left of the lens, showing a checked ledger
    # page; kept above the lens rim so neither shape bites the other.
    c.rect(288, 288, 350, 332, GLASS_LIGHT)
    c.frame(288, 288, 350, 332, TEAL_DARK, 5)
    c.line(319, 288, 319, 332, TEAL_DARK, 4)
    for y in (300, 312, 324):
        c.rect(296, y, 312, y + 4, GREY_LINE)
        c.rect(326, y, 342, y + 4, GREY_LINE)



def draw_scene():
    c = Canvas(WIDTH, HEIGHT)
    draw_background(c)

    # The building: an open ledger -- two cream pages with a centre crease.
    c.rect(92, 182, 300, 668, CREAM)
    c.rect(300, 182, 508, 668, CREAM_SHADE)
    # Faint ruled lines on the pages, kept behind the fittings.
    for y in range(292, 660, 26):
        c.rect(104, y, 288, y + 3, (238, 222, 186))
        c.rect(312, y, 496, y + 3, (240, 216, 172))
    c.rect(297, 182, 303, 668, (222, 196, 152))   # ledger spine crease
    c.frame(92, 182, 508, 668, INK, 4)
    # Base plinth.
    c.rect(92, 646, 508, 668, TEAL_DARK)

    draw_receipt_awning(c)
    draw_bunting(c)
    draw_facade_details(c)
    draw_door(c)
    draw_lens_window(c)
    draw_pencil_column(c, 54)
    draw_pencil_column(c, 508)
    draw_sign(c)
    draw_pots(c)
    return c


# --------------------------------------------------------------------------
# PNG encoding (stdlib only)
# --------------------------------------------------------------------------
def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter type: none
        raw.extend(canvas.pixels[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)  # 8-bit truecolour RGB
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    output_path = argv[0] if argv else "/output/entry.png"
    try:
        png = encode_png(draw_scene())
        directory = os.path.dirname(os.path.abspath(output_path))
        os.makedirs(directory, exist_ok=True)
        with open(output_path, "wb") as handle:
            handle.write(png)
    except Exception as exc:  # never fall back to writing beside the script
        print(f"failed to write {output_path}: {exc}", file=sys.stderr)
        raise
    print(f"wrote {output_path} ({WIDTH}x{HEIGHT}, {len(png)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
