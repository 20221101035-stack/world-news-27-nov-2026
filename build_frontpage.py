#!/usr/bin/env python3
"""Render the front page for Friday 27 November 2026 as a 1024x1024 PNG.

Everything on the page is drawn with Pillow and the Liberation Sans faces,
so the layout is fully deterministic: the same script always produces the
same bytes. The single photographic element is the dusk shot of the Europa
building in Brussels that illustrates the lead story; it carries no text.
Run from this directory:  python3 build_frontpage.py
The result is written to entry.png next to this script.
"""

from pathlib import Path

from PIL import Image as PImage
from PIL import ImageDraw as PDraw
from PIL import ImageFont as PFont

BOLD_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
REGULAR_PATH = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

PALETTE = {
    "paper": (250, 247, 240),
    "ink": (17, 17, 17),
    "red": (163, 18, 30),
    "grey": (74, 70, 64),
    "navy": (31, 58, 95),
    "teal": (14, 110, 110),
    "green": (46, 110, 58),
    "amber": (176, 106, 0),
    "slate": (90, 86, 78),
    "white": (255, 255, 255),
}

LEAD_HEADLINE = "EU SUMMIT ENDS WITHOUT UKRAINE FUNDING DEAL"
LEAD_DECK = (
    "After 12+ hours of talks, leaders fail to agree the 2028–2034 "
    "budget or a €45bn loan for Ukraine; 24 states backed the loan, "
    "but a final decision waits until December."
)

STORIES = [
    {
        "accent": "red",
        "place": "KUWAIT",
        "head": "DRONE STRIKE KILLS 2 ITALIANS IN KUWAIT",
        "body": "Two Rheinmetall technicians die at an air defence site; Italy and Kuwait blame Iran, which denies it.",
    },
    {
        "accent": "navy",
        "place": "JAZAN",
        "head": "HOUTHI MISSILE HITS SAUDI REFINERY; 1 DEAD",
        "body": "Strike on Aramco's Jazan refinery kills a Nepali worker and halts some operations.",
    },
    {
        "accent": "amber",
        "place": "KYIV",
        "head": "RUSSIA FIRES 155 DRONES; 110 DOWNED",
        "body": "Overnight barrage hits 27 sites; one man killed in Zaporizhzhia. Estonia scrambles NATO jets.",
    },
    {
        "accent": "teal",
        "place": "CANARY ISLANDS",
        "head": "8 DEAD ON MIGRANT BOAT OFF CANARIES",
        "body": "Boat carrying about 100 people rescued as arrivals hit a single-day record.",
    },
    {
        "accent": "green",
        "place": "WELLINGTON",
        "head": "NZ PARLIAMENT DEADLOCKED AFTER FINAL COUNT",
        "body": "Ruling coalition holds 65 of 130 seats, one short of a majority; the Opportunity Party decides.",
    },
    {
        "accent": "slate",
        "place": "IN BRIEF",
        "head": None,
        "body": None,
    },
]

BRIEF_ITEMS = [
    "Gaza: Israeli strikes kill 10 Palestinians, including a senior Hamas official.",
    "Karachi: death toll from building collapse rises to 7; 14 still missing.",
    "Congo: Ebola outbreak passes 12,000 cases, with 5,904 deaths.",
    "Brent crude rises to about $97.71, its first weekly gain in four weeks.",
]


class FrontPage:
    """A blank sheet plus a moving cursor; each method draws one band."""

    def __init__(self, width=1024, height=1024):
        self.width = width
        self.height = height
        self.sheet = PImage.new("RGB", (width, height), PALETTE["paper"])
        self.pen = PDraw.Draw(self.sheet)
        self.margin = 36
        self.left = self.margin
        self.right = width - self.margin
        self.cursor = 14
        self._faces = {}

    def face(self, bold, size):
        key = (bold, size)
        if key not in self._faces:
            path = BOLD_PATH if bold else REGULAR_PATH
            self._faces[key] = PFont.truetype(path, size)
        return self._faces[key]

    def centred(self, text, face):
        span = self.pen.textlength(text, font=face)
        return (self.width - span) / 2

    def fit_words(self, sentence, face, limit):
        tokens = sentence.split()
        rows = []
        current = ""
        for token in tokens:
            trial = (current + " " + token).strip()
            if self.pen.textlength(trial, font=face) <= limit:
                current = trial
            else:
                if current:
                    rows.append(current)
                current = token
        if current:
            rows.append(current)
        return rows

    def paragraph(self, rows, x, top, face, colour, leading):
        y = top
        for row in rows:
            self.pen.text((x, y), row, font=face, fill=colour)
            y += leading
        return y

    def rule(self, weight):
        self.pen.line(
            [(self.left, self.cursor), (self.right, self.cursor)],
            fill=PALETTE["ink"],
            width=weight,
        )

    def masthead(self):
        face = self.face(True, 60)
        title = "THE WORLD TODAY"
        self.pen.text(
            (self.centred(title, face), self.cursor),
            title,
            font=face,
            fill=PALETTE["ink"],
        )
        self.cursor += 74
        self.rule(4)
        self.cursor += 8

    def date_band(self):
        top = self.cursor
        self.pen.rectangle(
            [(self.left, top), (self.right, top + 44)],
            fill=PALETTE["red"],
        )
        face = self.face(True, 25)
        label = "FRIDAY, 27 NOVEMBER 2026"
        self.pen.text(
            (self.centred(label, face), top + 8),
            label,
            font=face,
            fill=PALETTE["white"],
        )
        self.cursor += 44 + 12

    def _place_photo(self, top):
        photo = PImage.open("lead-photo.webp").convert("RGB")
        box_w, box_h = 560, 300
        pic_w, pic_h = photo.size
        zoom = max(box_w / pic_w, box_h / pic_h)
        scaled_w = int(pic_w * zoom + 0.5)
        scaled_h = int(pic_h * zoom + 0.5)
        photo = photo.resize((scaled_w, scaled_h), PImage.LANCZOS)
        off_x = (scaled_w - box_w) // 2
        off_y = (scaled_h - box_h) // 2
        photo = photo.crop((off_x, off_y, off_x + box_w, off_y + box_h))
        self.sheet.paste(photo, (self.left, top))

    def lead_story(self):
        top = self.cursor
        self._place_photo(top)
        text_x = self.left + 560 + 22
        text_w = self.right - text_x
        kicker_face = self.face(True, 17)
        self.pen.text(
            (text_x, top + 2), "BRUSSELS", font=kicker_face, fill=PALETTE["red"]
        )
        head_face = self.face(True, 33)
        rows = self.fit_words(LEAD_HEADLINE, head_face, text_w)
        after_head = self.paragraph(
            rows, text_x, top + 32, head_face, PALETTE["ink"], 40
        )
        deck_face = self.face(False, 18)
        rows = self.fit_words(LEAD_DECK, deck_face, text_w)
        self.paragraph(rows, text_x, after_head + 10, deck_face, PALETTE["grey"], 24)
        self.cursor += 300 + 12
        self.rule(2)
        self.cursor += 14

    def _brief_list(self, cell_x, start_y, col_w):
        face = self.face(False, 15)
        y = start_y
        for item in BRIEF_ITEMS:
            rows = self.fit_words("•  " + item, face, col_w)
            y = self.paragraph(rows, cell_x, y, face, PALETTE["grey"], 19)
            y += 4

    def _story_cell(self, story, cell_x, cell_y, col_w):
        self.pen.rectangle(
            [(cell_x, cell_y), (cell_x + col_w, cell_y + 5)],
            fill=PALETTE[story["accent"]],
        )
        kick_face = self.face(True, 15)
        self.pen.text(
            (cell_x, cell_y + 13),
            story["place"],
            font=kick_face,
            fill=PALETTE["red"],
        )
        if story["head"] is None:
            self._brief_list(cell_x, cell_y + 42, col_w)
            return
        head_face = self.face(True, 21)
        rows = self.fit_words(story["head"], head_face, col_w)
        below_head = self.paragraph(
            rows, cell_x, cell_y + 42, head_face, PALETTE["ink"], 26
        )
        deck_face = self.face(False, 16)
        rows = self.fit_words(story["body"], deck_face, col_w)
        self.paragraph(rows, cell_x, below_head + 6, deck_face, PALETTE["grey"], 21)

    def story_grid(self):
        top = self.cursor
        col_w = (self.right - self.left - 2 * 20) // 3
        for row in range(2):
            for col in range(3):
                story = STORIES[row * 3 + col]
                cell_x = self.left + col * (col_w + 20)
                cell_y = top + row * (234 + 12)
                self._story_cell(story, cell_x, cell_y, col_w)
        self.cursor = top + 2 * 234 + 12

    def colophon(self):
        self.rule(2)
        self.cursor += 8
        face = self.face(False, 15)
        label = "THE WORLD TODAY  ·  27 NOVEMBER 2026"
        self.pen.text(
            (self.centred(label, face), self.cursor),
            label,
            font=face,
            fill=PALETTE["grey"],
        )


def build_front_page():
    page = FrontPage()
    page.masthead()
    page.date_band()
    page.lead_story()
    page.story_grid()
    page.colophon()
    out = Path("entry.png")
    page.sheet.save(out, optimize=True)
    check = PImage.open(out)
    assert check.size == (page.width, page.height), "saved canvas size drifted"
    print("colophon baseline y =", page.cursor + 20, "of", page.height)
    print("entry.png bytes:", out.stat().st_size)
    print("canvas:", page.sheet.size)


build_front_page()
