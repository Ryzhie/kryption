"""KRYPT//ON – first 25% build

right now this only does the two ciphers from my proposal:
  * caesar cipher (shift)
  * vigenere cipher (keyword)

you can encrypt and decrypt with both, and watch every letter get changed
one at a time (press the play button).

still to do: breaking the ciphers (brute force, frequency analysis etc.) and
the experiments part. thats the other 75%.

-------------------------------------------------------------------------------
HOW THIS FILE IS ORGANISED (top to bottom)

  1. the cipher functions           -> the actual maths, pure python
  2. colours + stylesheet           -> all the colours in one place
  3. little drawing widgets         -> StepByStepView, CipherWheel, KeyTape
  4. the main Window class          -> builds the screen and glues it together
  5. run()                          -> starts the app

the big idea is: the cipher functions don't know anything about the screen.
they just take text + key and give back the result PLUS a list of "steps"
(one little record for every character). the screen just draws those steps.
that means the picture you see IS what the algorithm did, not a fake copy of it.
-------------------------------------------------------------------------------
"""

# sys is only needed for sys.argv (the command line arguments) and sys.exit
import sys

# PySide6 is the GUI library. these are the bits of it we use:
#   QtCore  -> Qt (alignment flags etc), QTimer (a timer that fires repeatedly),
#              QRectF (a rectangle made of float numbers - used for drawing)
#   QtGui   -> QColor (colour), QFont (font), QPainter (the thing that draws),
#              QPen (the outline pen)
#   QtWidgets -> all the actual window pieces (buttons, boxes, layouts, etc)
from PySide6.QtCore import Qt, QTimer, QRectF
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

# the 26 letters in order. the index of a letter in this string is its number:
# A = 0, B = 1, ... Z = 25. this is the "number line" the ciphers work on.
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ===========================================================================
# 1. THE CIPHER CODE
# ===========================================================================
# both functions have the same shape:
#   input  -> text, the key, and decrypt=False (False means encrypt)
#   output -> (new_text, steps)
# "steps" is a list of dicts. one dict per character. each dict has:
#   "char"  = the letter that went in
#   "key"   = the key letter/number that was used
#   "shift" = the shift as a number (so the screen can draw +7 or +12)
#   "out"   = the letter that came out
#   "moved" = True if it was a letter, False if it was a space/punctuation
# ---------------------------------------------------------------------------

def caesar(text, shift, decrypt=False):
    """shift every letter by `shift` places. spaces and punctuation stay the same."""

    steps = []   # where we collect the one-record-per-character list
    out = []     # where we collect the new letters (we join them at the end)

    # go through the message one character at a time
    for ch in text:

        # only letters get shifted. ch.upper() means "a" counts as a letter too.
        if ch.upper() in ALPHABET:

            # turn the letter into its number: A=0, B=1 ... Z=25
            # ord("A") is 65, so ord("C") - 65 = 2. this is how we "count" letters.
            letter_num = ord(ch.upper()) - ord("A")

            if decrypt:
                # decrypt = go backwards the same amount.
                # the % 26 is the important bit: it wraps round the alphabet.
                # e.g. if letter_num is 0 and shift is 7 -> (0 - 7) % 26 = 19 (T).
                # python's % with a negative number still gives a positive result.
                new_num = (letter_num - shift) % 26
            else:
                # encrypt = go forwards. % 26 also stops "z + 7" going off
                # the end of the alphabet (25 + 7 = 32 -> 32 % 26 = 6 -> G)
                new_num = (letter_num + shift) % 26

            # turn the number back into a letter.
            # we check if the original was upper or lower case so we keep it
            # the same (ord("A") for capitals, ord("a") for lowercase).
            if ch.isupper():
                base = ord("A")
            else:
                base = ord("a")
            new_ch = chr(base + new_num)

            # save the record for the step viewer
            steps.append({
                "char": ch,
                "key": str(shift),
                "shift": shift,
                "out": new_ch,
                "moved": True,
            })
            out.append(new_ch)

        else:
            # spaces, commas, "!" etc. just stay exactly as they are.
            # moved = False tells the screen to draw them differently.
            steps.append({"char": ch, "key": "", "shift": 0, "out": ch, "moved": False})
            out.append(ch)

    # "".join(out) glues all the characters back into one normal string
    return "".join(out), steps


def vigenere(text, keyword, decrypt=False):
    """same as caesar but the shift comes from a keyword that repeats."""

    # clean the keyword: uppercase it, and throw away anything that isn't a letter
    # (so "le mon!" turns into "LEMON"). this is why spaces in the key can't
    # mess up the letter positions later on.
    keyword = "".join(c for c in keyword.upper() if c in ALPHABET)

    # if the key has NO letters at all we can't do anything, so raise an error.
    # the screen catches this and shows the error message instead of crashing!
    if keyword == "":
        raise ValueError("the key needs at least one letter from a to z")

    steps = []
    out = []

    # this counts ONLY the letters we've encrypted so far (not spaces).
    # that's important: spaces mustn't use up a key letter.
    key_position = 0

    for ch in text:

        if ch.upper() in ALPHABET:

            # pick which key letter to use. the % len(keyword) is what makes
            # the key REPEAT: e.g. with LEMON it goes L,E,M,O,N,L,E,M,O,N...
            key_letter = keyword[key_position % len(keyword)]

            # the key letter becomes a shift number the same way as before
            shift = ord(key_letter) - ord("A")

            # the letter we're encrypting, as a number 0-25
            letter_num = ord(ch.upper()) - ord("A")

            if decrypt:
                # subtract the shift (same wrap-round trick as caesar)
                new_num = (letter_num - shift) % 26
            else:
                new_num = (letter_num + shift) % 26

            # back to a letter, keeping the case
            if ch.isupper():
                base = ord("A")
            else:
                base = ord("a")
            new_ch = chr(base + new_num)

            steps.append({
                "char": ch,
                "key": key_letter,
                "shift": shift,
                "out": new_ch,
                "moved": True,
            })
            out.append(new_ch)

            # only now do we move on to the next key letter
            key_position += 1

        else:
            # space or punctuation: leave it alone and DON'T move the key
            steps.append({"char": ch, "key": "", "shift": 0, "out": ch, "moved": False})
            out.append(ch)

    return "".join(out), steps


# ===========================================================================
# 2. COLOURS + STYLESHEET
# ===========================================================================
# all the colours are named here so I only have to change them in one place.
BG = "#0b0f0e"        # main background (almost black)
PANEL = "#0f1c17"     # box background
BORDER = "#1d4a36"    # thin box outline
GREEN = "#00ffa3"     # the main neon green
CYAN = "#22d3ee"      # the second colour (used for the "operation")
DIM = "#69a892"       # less bright text
FAINT = "#3c6e5e"     # barely there text (labels like IN / KEY / OUT)
TEXT = "#d9fff2"      # normal bright text

# one short stylesheet for the whole app: dark background, monospace font,
# and the button/box borders. (a stylesheet is just a bit of text like CSS
# for websites. you can also style single widgets with widget.setStyleSheet
# - i do that for a few things further down)
STYLE = """
QWidget {
    font-family: "JetBrains Mono", monospace;
    font-size: 12px;
    color: #d9fff2;
}
QMainWindow, QWidget#root { background: #0b0f0e; }
QPushButton {
    background: #132a22;
    border: 1px solid #1d6a4a;
    padding: 6px 12px;
}
QPushButton[on="true"] { background: #00ffa3; color: #000000; font-weight: bold; }
QPushButton#go { background: #00ffa3; color: #000000; font-weight: bold; }
QPlainTextEdit, QLineEdit, QSpinBox {
    background: #050b0a;
    border: 1px solid #1d4a36;
    padding: 6px;
}
"""


# ===========================================================================
# 3. THE LITTLE DRAWING WIDGETS
# ===========================================================================
# a "widget" is just a rectangle on the screen that can draw itself.
# anything that's not standard (like the step cells or the wheel) I have to
# draw myself. the way that works in Qt is you override paintEvent():
# Qt calls it whenever the widget needs redrawing, and inside it I use a
# QPainter to draw rectangles, lines and text.
# when the data changes I call self.update() which just asks Qt to
# call paintEvent() again.
# ---------------------------------------------------------------------------

class StepByStepView(QWidget):
    """draws each letter as a little cell: in -> what happened -> out"""

    def __init__(self):
        super().__init__()
        # these start empty. show_steps() fills them in.
        self.steps = []          # the list of step dicts from caesar()/vigenere()
        self.cursor = 0          # which step is highlighted right now
        self.mode = "caesar"     # "caesar" or "vigenere" (changes how the middle row draws)
        self.decrypt = False
        # minimum size so the window can't shrink the box too small
        self.setMinimumHeight(150)

    def show_steps(self, steps, mode, cursor=0):
        # called from the main window whenever the message or the key changes
        self.steps = steps
        self.mode = mode
        self.cursor = cursor
        self.update()            # ask Qt to redraw it

    def set_cursor(self, cursor):
        # called when the slider moves or the play timer ticks
        self.cursor = cursor
        self.update()

    def paintEvent(self, event):
        # this is where the drawing happens.
        # p is the "painter" - everything I draw goes through it.
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # w and h = the current size of the widget (it changes when the window resizes)
        width, height = self.width(), self.height()

        # paint the background and the border
        painter.fillRect(self.rect(), QColor("#010506"))
        painter.setPen(QPen(QColor(BORDER), 1))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

        # if there's nothing to show, print a hint and stop
        if not self.steps:
            painter.setPen(QColor(FAINT))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                       "type a message and a key, then press play to watch it happen")
            return

        # each letter gets a cell that is 56 pixels wide.
        cell = 56

        # how many cells fit on the screen at once?
        cells_that_fit = max(1, (width - 16) // cell)

        # the cursor might be off the right edge of the screen, so we "scroll"
        # a window of `cells_that_fit` cells around the cursor (start = first visible
        # letter, cursor in the middle roughly).
        start = self.cursor - cells_that_fit // 2
        start = max(0, min(start, max(0, len(self.steps) - cells_that_fit)))

        # the three little labels down the left side
        painter.setFont(QFont("JetBrains Mono", 8))
        painter.setPen(QColor(FAINT))
        painter.drawText(8, 14, "IN")
        painter.drawText(8, 62, "KEY")
        painter.drawText(8, 110, "OUT")

        # draw each visible cell
        for slot in range(cells_that_fit):
            step_number = start + slot    # the real index of this letter in the message
            if step_number >= len(self.steps):
                break                     # ran out of letters
            step = self.steps[step_number]
            left_edge = 28 + slot * cell  # left edge of this cell
            box = QRectF(left_edge, 18, cell - 8, height - 28)

            # the highlighted (current) cell gets a green box
            if step_number == self.cursor:
                painter.fillRect(box, QColor(0, 255, 163, 26))   # transparent green fill
                painter.setPen(QPen(QColor(GREEN), 1))
                painter.drawRect(box)
            else:
                painter.setPen(QPen(QColor("#0d231a"), 1))
                painter.drawRect(box)

            # row 1: the letter that went IN
            painter.setFont(QFont("JetBrains Mono", 13))
            painter.setPen(QColor(TEXT if step["moved"] else FAINT))
            painter.drawText(QRectF(left_edge, 26, cell - 8, 22), Qt.AlignmentFlag.AlignCenter,
                       step["char"] if step["char"] != " " else "·")

            # row 2: WHAT HAPPENED to it
            if step["moved"]:
                painter.setFont(QFont("JetBrains Mono", 10, QFont.Weight.Bold))
                painter.setPen(QColor(CYAN))
                if self.mode == "caesar":
                    # just show the shift: +7 or -7
                    sign = "-" if self.decrypt else "+"
                    text = f"{sign}{step['shift']}"
                else:
                    # vigenere: show the key letter and its shift, e.g. L+11
                    sign = "-" if self.decrypt else "+"
                    text = step["key"] + sign + str(step["shift"])
                painter.drawText(QRectF(left_edge, 54, cell - 8, 18), Qt.AlignmentFlag.AlignCenter, text)
            else:
                painter.setFont(QFont("JetBrains Mono", 8))
                painter.setPen(QColor(FAINT))
                painter.drawText(QRectF(left_edge, 54, cell - 8, 18), Qt.AlignmentFlag.AlignCenter, "same")

            # row 3: the letter that came OUT
            painter.setFont(QFont("JetBrains Mono", 13, QFont.Weight.Bold))
            painter.setPen(QColor(GREEN if step["moved"] else FAINT))
            painter.drawText(QRectF(left_edge, 82, cell - 8, 24), Qt.AlignmentFlag.AlignCenter,
                       step["out"] if step["out"] != " " else "·")

        # little "3 / 26" counter in the top right
        painter.setFont(QFont("JetBrains Mono", 8))
        painter.setPen(QColor(DIM))
        painter.drawText(width - 110, 14, f"{self.cursor + 1} / {len(self.steps)}")


class CipherWheel(QWidget):
    """the caesar wheel – outer ring normal alphabet, inner ring the shifted one"""

    def __init__(self):
        super().__init__()
        self.shift = 0     # how far the inner ring is turned
        self.active = None # which letter is highlighted (0-25) or None
        self.setFixedSize(190, 190)   # the wheel is always this size

    def set_wheel(self, shift, active=None):
        self.shift = shift % 26
        self.active = active
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # cx, cy = the centre point of the circle
        centre_x, centre_y = self.width() / 2, self.height() / 2

        # background circle + two rings (radii 84 and 66 pixels)
        painter.setPen(QPen(QColor(BORDER), 1))
        painter.setBrush(QColor("#010506"))
        painter.drawEllipse(QRectF(3, 3, self.width() - 6, self.height() - 6))
        for r in (84, 66):
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QRectF(centre_x - r, centre_y - r, 2 * r, 2 * r))

        # trigonometry time. to put 26 letters evenly round a circle we go
        # 360/26 degrees each time. the -90 starts at the top of the circle.
        # cos(angle) gives the x offset, sin(angle) gives the y offset.
        import math
        painter.setFont(QFont("JetBrains Mono", 8, QFont.Weight.Bold))
        for letter_index in range(26):
            angle = (-90 + letter_index * 360 / 26) * math.pi / 180

            # outer ring: the normal alphabet (A B C ...)
            outer_x = centre_x + 76 * math.cos(angle)
            outer_y = centre_y + 76 * math.sin(angle)

            # inner ring: the alphabet shifted by `shift`
            inner_x = centre_x + 58 * math.cos(angle)
            inner_y = centre_y + 58 * math.sin(angle)

            # is this the highlighted letter?
            is_highlighted = self.active is not None and letter_index == self.active

            if is_highlighted:
                # draw a little circle behind both letters
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor(0, 255, 163, 70))
                painter.drawEllipse(QRectF(outer_x - 8, outer_y - 8, 16, 16))
                painter.setBrush(QColor(34, 211, 238, 70))
                painter.drawEllipse(QRectF(inner_x - 8, inner_y - 8, 16, 16))

            painter.setPen(QColor(GREEN if is_highlighted else DIM))
            painter.drawText(QRectF(outer_x - 8, outer_y - 7, 16, 14), Qt.AlignmentFlag.AlignCenter,
                             chr(65 + letter_index))

            # the inner letter is the outer letter + shift, wrapping round at 26
            shifted = chr(65 + (letter_index + self.shift) % 26)
            painter.setPen(QColor(CYAN if is_highlighted else FAINT))
            painter.drawText(QRectF(inner_x - 8, inner_y - 7, 16, 14), Qt.AlignmentFlag.AlignCenter, shifted)

        # "k = 7" in the middle
        painter.setPen(QColor(GREEN))
        painter.setFont(QFont("JetBrains Mono", 10, QFont.Weight.Bold))
        painter.drawText(QRectF(centre_x - 30, centre_y - 16, 60, 18), Qt.AlignmentFlag.AlignCenter, f"k = {self.shift}")

        # small explanation under it
        painter.setPen(QColor(FAINT))
        painter.setFont(QFont("JetBrains Mono", 7))
        painter.drawText(QRectF(centre_x - 30, centre_y + 2, 60, 12), Qt.AlignmentFlag.AlignCenter, "outer + k = inner")


class KeyTape(QWidget):
    """shows the vigenere keyword stretched out over the message"""

    def __init__(self):
        super().__init__()
        self.key_tape = ""
        self.setMinimumHeight(48)
        self.setMaximumHeight(48)

    def set_tape(self, tape):
        self.key_tape = tape
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # same background + border as the other panels
        painter.fillRect(self.rect(), QColor("#010506"))
        painter.setPen(QPen(QColor(BORDER), 1))
        painter.drawRect(self.rect().adjusted(0, 0, -1, -1))

        painter.setFont(QFont("JetBrains Mono", 8))
        painter.setPen(QColor(CYAN))
        painter.drawText(10, 14, "REPEATING KEY")

        painter.setFont(QFont("JetBrains Mono", 9))
        painter.setPen(QColor(DIM))
        # only show the first 150 characters so it doesn't run off the box
        painter.drawText(10, 34, self.key_tape[:150] if self.key_tape else "—")


# ===========================================================================
# 4. THE MAIN WINDOW
# ===========================================================================
# this is the big class that builds the whole screen.
# quick Qt crash course for the things used below:
#   - a LAYOUT decides where widgets go: QHBoxLayout = left to right,
#     QVBoxLayout = top to bottom. widgets put in a layout never overlap!
#     (the first GUI attempt in evidence 08 didn't use layouts - that's why
#      everything was on top of each other)
#   - `some_button.clicked.connect(self.function)` means "when this button
#     is clicked, call this function" (that's a signal -> slot connection)
#   - `some_box.textChanged.connect(...)` same thing but for text changing -
#     this is why the output updates live while you type!
#   - setProperty("on", True) + style().unpolish/polish = how I re-run the
#     stylesheet rule so the active button turns green
# ---------------------------------------------------------------------------

class KryptonWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("KRYPT//ON — 25% build")
        self.resize(1180, 760)

        # --- the app's "state" (everything that changes as you use it) ---
        self.cipher = "caesar"      # which cipher is selected
        self.mode = "encrypt"       # encrypt or decrypt
        self.steps = []             # the current list of step dicts
        self.result = ""            # the current output text
        self.cursor = 0             # which step is highlighted

        # a timer that ticks every 120 milliseconds while you're playing.
        # every tick moves the cursor on by one letter (see next_step).
        self.play_timer = QTimer(self)
        self.play_timer.setInterval(120)
        self.play_timer.timeout.connect(self.next_step)

        # build the widgets, then pick the starting cipher/mode and calculate
        self.build_window()
        self.change_cipher("caesar")
        self.recalculate()

    # ------------------------------------------------------------------ ui
    def build_window(self):
        # the central widget = the main area of the window
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)

        # the outer layout: top bar, then the body underneath
        whole_page = QVBoxLayout(root)
        whole_page.setContentsMargins(0, 0, 0, 0)
        whole_page.setSpacing(0)

        # ---- top bar ----
        top = QFrame()
        top.setObjectName("topbar")
        top.setStyleSheet("#topbar { background: #050b0a; border-bottom: 1px solid #1d4a36; }")
        top.setFixedHeight(50)
        top_layout = QHBoxLayout(top)
        top_layout.setContentsMargins(18, 0, 18, 0)
        title = QLabel("KRYPT//ON")
        title.setStyleSheet("color: #00ffa3; font-size: 20px; font-weight: bold;")
        top_layout.addWidget(title)
        top_layout.addWidget(QLabel("   Cryptanalysis workbench"))
        top_layout.addStretch(1)          # pushes the next thing to the right edge
        online = QLabel("● WORK IN PROGRESS")
        online.setStyleSheet(f"color: {GREEN}; font-size: 10px;")
        top_layout.addWidget(online)
        whole_page.addWidget(top)

        # ---- body ----
        body = QVBoxLayout()
        body.setContentsMargins(20, 12, 20, 12)
        body.setSpacing(10)

        # small helper that makes one of the dark boxes with a border.
        # the "#box" bit is important: without it the style would also get
        # passed down to everything inside the box and put borders round those too!
        def new_panel():
            box = QFrame()
            box.setObjectName("box")
            box.setStyleSheet(f"#box {{ background: {PANEL}; border: 1px solid {BORDER}; }}")
            return box

        # ---- controls row: cipher buttons, mode buttons, the key, GO ----
        controls = new_panel()
        controls_row = QHBoxLayout(controls)        # left to right
        controls_row.setContentsMargins(12, 8, 12, 8)
        controls_row.setSpacing(8)

        controls_row.addWidget(self.label("CIPHER"))
        self.caesar_btn = QPushButton("CAESAR")
        self.vigenere_btn = QPushButton("VIGENERE")
        for button in (self.caesar_btn, self.vigenere_btn):
            button.setCheckable(True)     # stays pressed in when clicked
            controls_row.addWidget(button)
        # the lambda just means "when clicked call change_cipher with this value"
        self.caesar_btn.clicked.connect(lambda: self.change_cipher("caesar"))
        self.vigenere_btn.clicked.connect(lambda: self.change_cipher("vigenere"))

        controls_row.addSpacing(10)
        controls_row.addWidget(self.label("MODE"))
        self.encrypt_btn = QPushButton("ENCRYPT")
        self.decrypt_btn = QPushButton("DECRYPT")
        for button in (self.encrypt_btn, self.decrypt_btn):
            button.setCheckable(True)
            controls_row.addWidget(button)
        self.encrypt_btn.clicked.connect(lambda: self.change_mode("encrypt"))
        self.decrypt_btn.clicked.connect(lambda: self.change_mode("decrypt"))

        controls_row.addSpacing(10)
        controls_row.addWidget(self.label("KEY"))

        # the key box is DIFFERENT for each cipher (a number box for caesar,
        # a text box for vigenere). a QStackedWidget shows only one of its
        # pages at a time, so I can swap between the two with setCurrentIndex.
        self.key_stack = QStackedWidget()

        # page 0: caesar = a spin box with numbers 1 to 25
        caesar_box = QWidget()
        caesar_key_row = QHBoxLayout(caesar_box)
        caesar_key_row.setContentsMargins(0, 0, 0, 0)
        self.shift_box = QSpinBox()
        self.shift_box.setRange(1, 25)
        self.shift_box.setValue(7)
        self.shift_box.valueChanged.connect(self.recalculate)  # live update on change
        caesar_key_row.addWidget(self.shift_box)
        caesar_key_row.addWidget(QLabel("(1-25)"))
        caesar_key_row.addStretch(1)
        self.key_stack.addWidget(caesar_box)

        # page 1: vigenere = a normal text box for the keyword
        vig_box = QWidget()
        vigenere_key_row = QHBoxLayout(vig_box)
        vigenere_key_row.setContentsMargins(0, 0, 0, 0)
        self.keyword_box = QLineEdit("LEMON")
        self.keyword_box.setMinimumWidth(280)
        self.keyword_box.textChanged.connect(self.recalculate)  # live update on typing
        vigenere_key_row.addWidget(self.keyword_box)
        self.key_stack.addWidget(vig_box)
        controls_row.addWidget(self.key_stack, 1)   # the 1 makes it stretch to fill the gap

        self.go_btn = QPushButton("GO")
        self.go_btn.setObjectName("go")
        self.go_btn.clicked.connect(self.recalculate)
        controls_row.addWidget(self.go_btn)
        body.addWidget(controls)

        # ---- message in / message out ----
        message_row = QHBoxLayout()
        message_row.setSpacing(10)

        in_frame = new_panel()
        in_layout = QVBoxLayout(in_frame)
        in_layout.setContentsMargins(12, 8, 12, 10)
        in_layout.addWidget(self.label("MESSAGE IN"))
        self.in_box = QPlainTextEdit()      # a multi-line text box
        self.in_box.setPlainText("Meet me at the old library")
        self.in_box.setMinimumHeight(70)
        self.in_box.setMaximumHeight(80)
        self.in_box.textChanged.connect(self.recalculate)
        in_layout.addWidget(self.in_box)
        message_row.addWidget(in_frame, 1)

        out_frame = new_panel()
        out_layout = QVBoxLayout(out_frame)
        out_layout.setContentsMargins(12, 8, 12, 10)
        out_layout.addWidget(self.label("MESSAGE OUT"))
        self.out_box = QPlainTextEdit()
        self.out_box.setStyleSheet("color: #00ffa3;")   # green text
        self.out_box.setReadOnly(True)                   # can't type in the output
        self.out_box.setMinimumHeight(70)
        self.out_box.setMaximumHeight(80)
        out_layout.addWidget(self.out_box)
        message_row.addWidget(out_frame, 1)
        body.addLayout(message_row)

        # ---- the visual bit: the trace, the wheel, the key tape, controls ----
        vis = new_panel()
        vis_layout = QVBoxLayout(vis)
        vis_layout.setContentsMargins(12, 8, 12, 10)
        vis_layout.setSpacing(6)

        viewer_heading = QHBoxLayout()
        viewer_heading.addWidget(self.label("WATCH EACH LETTER GET CHANGED"))
        viewer_heading.addStretch(1)
        self.playing_label = QLabel("")
        self.playing_label.setStyleSheet(f"color: {DIM}; font-size: 10px;")
        viewer_heading.addWidget(self.playing_label)
        vis_layout.addLayout(viewer_heading)

        # the trace on the left, the wheel on the right
        viewer_row = QHBoxLayout()
        viewer_row.setSpacing(10)
        self.trace = StepByStepView()
        viewer_row.addWidget(self.trace, 1)       # the 1 = take up the spare room
        self.wheel = CipherWheel()
        viewer_row.addWidget(self.wheel)
        vis_layout.addLayout(viewer_row, 1)

        # the key tape (only shown for vigenere - hidden in change_cipher)
        self.tape = KeyTape()
        vis_layout.addWidget(self.tape)

        # playback controls: back, play/pause, next, a slider, a counter
        playback_row = QHBoxLayout()
        playback_row.setSpacing(8)
        self.back_btn = QPushButton("<")
        self.back_btn.setFixedWidth(40)
        self.back_btn.clicked.connect(lambda: self.move_cursor(-1))
        self.play_btn = QPushButton("▶ PLAY")
        self.play_btn.setFixedWidth(90)
        self.play_btn.clicked.connect(self.toggle_play)
        self.next_btn = QPushButton(">")
        self.next_btn.setFixedWidth(40)
        self.next_btn.clicked.connect(lambda: self.move_cursor(1))
        playback_row.addWidget(self.back_btn)
        playback_row.addWidget(self.play_btn)
        playback_row.addWidget(self.next_btn)

        # the slider = a bar you can drag. valueChanged fires when it moves.
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.valueChanged.connect(self.slider_moved)
        playback_row.addWidget(self.slider, 1)

        self.count_label = QLabel("0 / 0")
        self.count_label.setStyleSheet(f"color: {DIM};")
        playback_row.addWidget(self.count_label)
        vis_layout.addLayout(playback_row)

        body.addWidget(vis, 1)

        # the one-line explanation under everything ("M + 7 = T" etc)
        self.info = QLabel("")
        self.info.setStyleSheet(f"color: {DIM}; font-size: 11px;")
        body.addWidget(self.info)

        whole_page.addLayout(body, 1)

    def label(self, text):
        # small helper so I don't repeat these lines every time
        lbl = QLabel(text)
        lbl.setStyleSheet(f"color: {CYAN}; font-size: 10px; font-weight: bold; letter-spacing: 2px;")
        return lbl

    # ------------------------------------------------------------- actions
    def change_cipher(self, cipher):
        self.cipher = cipher

        # make the selected cipher button green and the other one normal
        self.caesar_btn.setProperty("on", cipher == "caesar")
        self.vigenere_btn.setProperty("on", cipher == "vigenere")
        for button in (self.caesar_btn, self.vigenere_btn):
            button.style().unpolish(button)   # makes Qt re-read the stylesheet for it
            button.style().polish(button)

        # swap the key box to the right one (0 = caesar, 1 = vigenere)
        self.key_stack.setCurrentIndex(0 if cipher == "caesar" else 1)

        # the wheel is only for caesar, the key tape is only for vigenere
        self.wheel.setVisible(cipher == "caesar")
        self.tape.setVisible(cipher == "vigenere")

        self.recalculate()

    def change_mode(self, mode):
        self.mode = mode
        self.encrypt_btn.setProperty("on", mode == "encrypt")
        self.decrypt_btn.setProperty("on", mode == "decrypt")
        for button in (self.encrypt_btn, self.decrypt_btn):
            button.style().unpolish(button)
            button.style().polish(button)
        self.recalculate()

    def recalculate(self):
        # this is the main "do the work" function. it gets called whenever the
        # message, the key, the cipher or the mode changes.
        text = self.in_box.toPlainText()

        try:
            if self.cipher == "caesar":
                result, steps = caesar(text, self.shift_box.value(), self.mode == "decrypt")
            else:
                result, steps = vigenere(text, self.keyword_box.text(), self.mode == "decrypt")
        except ValueError as err:
            # vigenere raises ValueError if the keyword has no letters.
            # instead of crashing we show the message on the info line.
            self.steps = []
            self.result = ""
            self.out_box.setPlainText("")
            self.trace.show_steps([], self.cipher)
            self.info.setText("ERROR: " + str(err))
            self.count_label.setText("0 / 0")
            return

        self.steps = steps
        self.result = result

        # don't let the cursor go past the end of the message
        self.cursor = min(self.cursor, max(0, len(steps) - 1))

        self.out_box.setPlainText(result)
        self.trace.show_steps(steps, self.cipher, self.cursor)

        # update the slider without it firing slider_moved (that would loop)
        self.slider.blockSignals(True)
        self.slider.setRange(0, max(0, len(steps) - 1))
        self.slider.setValue(self.cursor)
        self.slider.blockSignals(False)

        self.count_label.setText(f"{self.cursor + 1 if steps else 0} / {len(steps)}")
        self.show_caption()
        self.update_wheel()
        self.update_tape()

    def update_wheel(self):
        # tell the wheel which shift and which letter to highlight
        if self.cipher != "caesar":
            return
        if self.steps and self.steps[self.cursor]["moved"]:
            ch = self.steps[self.cursor]["char"].upper()
            self.wheel.set_wheel(self.shift_box.value(), ord(ch) - ord("A"))
        else:
            self.wheel.set_wheel(self.shift_box.value(), None)

    def update_tape(self):
        # build the repeating key string that lines up with the message.
        # spaces get a blank so the letters still line up correctly.
        if self.cipher != "vigenere":
            return
        word = "".join(c for c in self.keyword_box.text().upper() if c in ALPHABET)
        text = self.in_box.toPlainText()
        if not word:
            self.tape.set_tape("")
            return
        tape = []
        pos = 0
        for ch in text:
            if ch.upper() in ALPHABET:
                tape.append(word[pos % len(word)])
                pos += 1
            else:
                tape.append(" ")
        self.tape.set_tape("".join(tape))

    def show_caption(self):
        # the one-line sentence at the bottom explaining the current step
        if not self.steps:
            self.info.setText("")
            return
        step = self.steps[self.cursor]
        if not step["moved"]:
            self.info.setText(f'"{step["char"]}" is not a letter, so it stays as it is.')
        elif self.cipher == "caesar":
            sign = "minus" if self.mode == "decrypt" else "plus"
            self.info.setText(f'{step["char"]} {sign} {step["shift"]} places in the alphabet = {step["out"]}.')
        else:
            sign = "minus" if self.mode == "decrypt" else "plus"
            self.info.setText(f'key letter {step["key"]} means {sign} {step["shift"]}: '
                              f'{step["char"]} becomes {step["out"]}.')

    def slider_moved(self, value):
        # when the slider is dragged, jump to that step
        self.cursor = value
        self.apply_cursor()

    def move_cursor(self, delta):
        # the < and > buttons: move one step back or forward
        if not self.steps:
            return
        self.play_timer.stop()             # moving by hand stops the auto play
        self.play_btn.setText("▶ PLAY")
        self.cursor = max(0, min(len(self.steps) - 1, self.cursor + delta))
        self.apply_cursor()

    def apply_cursor(self):
        # update everything that depends on where the cursor is
        if not self.steps:
            return
        self.trace.set_cursor(self.cursor)

        self.slider.blockSignals(True)
        self.slider.setValue(self.cursor)
        self.slider.blockSignals(False)

        self.count_label.setText(f"{self.cursor + 1} / {len(self.steps)}")
        self.show_caption()
        self.update_wheel()

    def toggle_play(self):
        # play button: if it's already playing, pause it. otherwise start it.
        if self.play_timer.isActive():
            self.play_timer.stop()
            self.play_btn.setText("▶ PLAY")
        else:
            if not self.steps:
                return
            # if we're at the end, start again from the beginning
            if self.cursor >= len(self.steps) - 1:
                self.cursor = 0
            self.play_btn.setText("❚❚ PAUSE")
            self.play_timer.start()

    def next_step(self):
        # called by the timer every 120ms while playing
        if self.cursor >= len(self.steps) - 1:
            # reached the last letter: stop and show the full output
            self.play_timer.stop()
            self.play_btn.setText("▶ PLAY")
            self.out_box.setPlainText(self.result)
            return
        self.cursor += 1
        self.apply_cursor()
        # reveal the output slowly while its playing
        self.out_box.setPlainText(self.result[: self.cursor + 1])


# ===========================================================================
# 5. STARTING THE APP
# ===========================================================================

def run():
    # every Qt app needs exactly one QApplication. sys.argv passes any
    # command-line arguments through (we don't use any, but Qt expects it).
    app = QApplication(sys.argv)
    app.setStyle("Fusion")            # a clean base style so my stylesheet looks the same everywhere
    app.setStyleSheet(STYLE)          # apply all the colours from the top of the file

    window = KryptonWindow()                 # make the window
    window.show()                     # ...and actually put it on the screen

    # app.exec() runs the event loop: it waits for clicks, typing, timers etc.
    # sys.exit() makes the program finish cleanly when the window is closed.
    sys.exit(app.exec())


# this only runs when the file is executed directly (python3 krypt_on.py),
# not if some other file imports it.
if __name__ == "__main__":
    run()
