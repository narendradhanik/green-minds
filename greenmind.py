"""
env_game_fullscreen_no_music.py

Fullscreen Environment Learning Games (Tkinter)
- All-in-one single-file app.
- No music / no pygame dependency.
- Fullscreen by default (press Esc to exit).
- Animated header (clouds, sun, swaying trees, running kids, floating leaves).
- Score, level & badge tracking.
- 5 games included: Puzzle Match, Sorting (drag & drop), Memory Match, Eco Quiz, Trash Catch.
- Copy-paste into a file (e.g. env_game_fullscreen_no_music.py) and run: python env_game_fullscreen_no_music.py

This version intentionally contains NO music/toggle-music code.
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import time
import math
import os
import sys

# ----------------- Helper animations/utilities -----------------


def spawn_confetti(canvas, x, y, n=18):
    """Simple confetti effect on a canvas at (x, y)."""
    pieces = []
    colors = ["#FDD835", "#FF7043", "#66BB6A", "#42A5F5", "#AB47BC", "#EC407A"]
    for i in range(n):
        r = random.randint(4, 9)
        oid = canvas.create_oval(x - r, y - r, x + r, y + r, fill=random.choice(colors), outline="")
        pieces.append([oid, random.uniform(-3.5, 3.5), random.uniform(-7.5, -2.0)])
    def step():
        alive = False
        for p in pieces:
            if p[0] is None:
                continue
            oid, dx, dy = p
            try:
                canvas.move(oid, dx, dy)
            except Exception:
                continue
            p[2] += 0.35  # gravity
            coords = canvas.coords(oid)
            if coords and coords[1] < canvas.winfo_height() + 30:
                alive = True
            else:
                try:
                    canvas.delete(oid)
                except Exception:
                    pass
                p[0] = None
        if alive:
            canvas.after(35, step)
    step()


def create_gradient(canvas, x1, y1, x2, y2, colors, direction='vertical'):
    """Draw a stepped gradient on the canvas between (x1,y1)-(x2,y2)."""
    count = max(1, len(colors))
    if direction == 'horizontal':
        total = int(x2 - x1)
        step = max(1, total // count)
        for i, color in enumerate(colors):
            xa = x1 + i * step
            xb = x1 + (i + 1) * step if i < count - 1 else x2
            canvas.create_rectangle(xa, y1, xb, y2, fill=color, outline="")
    else:
        total = int(y2 - y1)
        step = max(1, total // count)
        for i, color in enumerate(colors):
            ya = y1 + i * step
            yb = y1 + (i + 1) * step if i < count - 1 else y2
            canvas.create_rectangle(x1, ya, x2, yb, fill=color, outline="")


# ----------------- Main Fullscreen App -----------------


class EnvGamesApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Environment Learning Games")
        # Fullscreen on start
        self.attributes("-fullscreen", True)
        self.bind("<Escape>", lambda e: self.destroy())  # exit on Escape
        # allow toggling fullscreen with F11
        self.fullscreen = True
        self.bind("<F11>", self._toggle_fullscreen)

        # screen dims
        self.update_idletasks()
        self.SW = self.winfo_screenwidth()
        self.SH = self.winfo_screenheight()

        # Score / level
        self.score = 0
        self.level = "Beginner"
        self.badge = "Eco Starter"

        # main layout: header + content area
        self.header_h = int(self.SH * 0.28)
        self.header = tk.Canvas(self, height=self.header_h, bg="#a7e7ff", highlightthickness=0)
        self.header.pack(fill="x", side="top")
        self.content = tk.Canvas(self, bg="#f7fff6", highlightthickness=0)
        self.content.pack(fill="both", expand=True)

        # animated scene elements
        self.clouds = []
        self.trees = []
        self.kids = []
        self.leaves = []
        self.sun = None
        self.title_text = None

        # build header + menu
        self._build_header_scene()
        self._create_menu_row()

        # start animation loop
        self.after(30, self._animate_header)

    def _toggle_fullscreen(self, event=None):
        self.fullscreen = not self.fullscreen
        self.attributes("-fullscreen", self.fullscreen)

    def _build_header_scene(self):
        # sun
        sun_size = int(self.header_h * 0.6)
        self.sun = self.header.create_oval(self.SW - sun_size - 100, 20, self.SW - 100, 20 + sun_size,
                                           fill="#FFD54F", outline="#FFB300", width=3)
        # title (shadow + main)
        self.header.create_text(self.SW // 2 + 3, int(self.header_h * 0.6) + 3,
                                text="Environment Learning Games", font=("Helvetica", int(self.header_h * 0.12), "bold"),
                                fill="#0a4b2a")
        self.title_text = self.header.create_text(self.SW // 2, int(self.header_h * 0.6),
                                                 text="Environment Learning Games",
                                                 font=("Helvetica", int(self.header_h * 0.12), "bold"),
                                                 fill="#f1f8e9")

        # clouds
        for i in range(6):
            x = random.randint(-300, self.SW)
            y = random.randint(5, int(self.header_h * 0.35))
            w = random.randint(140, 320)
            cloud = self.header.create_oval(x, y, x + w, y + 60, fill="white", outline="")
            speed = random.uniform(0.35, 1.1)
            self.clouds.append({"id": cloud, "speed": speed})

        # trees along bottom of header
        base_y = int(self.header_h * 0.9)
        for i in range(6):
            tx = int(80 + i * (self.SW - 160) / 5)
            trunk = self.header.create_rectangle(tx - 12, base_y - 80, tx + 12, base_y + 6, fill="#8d6e63", outline="")
            leaves = self.header.create_oval(tx - 60, base_y - 180, tx + 60, base_y - 48, fill="#2e7d32", outline="")
            self.trees.append({"trunk": trunk, "leaves": leaves, "phase": random.uniform(0, 6.28), "base_x": tx})

        # kids running left to right
        for i in range(4):
            start_x = -140 * i - 60
            body = self.header.create_oval(start_x, base_y - 44, start_x + 42, base_y - 6, fill="#ff9aa2", outline="#b25b63")
            head = self.header.create_oval(start_x + 8, base_y - 64, start_x + 26, base_y - 46, fill="#ffddb3", outline="")
            self.kids.append({"body": body, "head": head, "speed": 2.0 + i * 0.6})

        # leaf particles
        for i in range(18):
            x = random.randint(10, self.SW - 10)
            y = random.randint(base_y - 160, base_y - 20)
            lid = self.header.create_oval(x, y, x + 6, y + 6, fill="#9ccc65", outline="")
            self.leaves.append({"id": lid, "dx": random.uniform(-0.8, 0.8), "dy": random.uniform(-1.8, -0.6)})

    def _create_menu_row(self):
        # create a centered row of buttons in the content canvas
        menu_frame = tk.Frame(self.content, bg="", bd=0)
        buttons = [
            ("Puzzle Match", self._open_puzzle, "#ff7979"),
            ("Sorting Game", self._open_sorting, "#f6e58d"),
            ("Memory Match", self._open_memory, "#7ed6df"),
            ("Eco Quiz", self._open_quiz, "#badc58"),
            ("Trash Catch", self._open_trash, "#dff9fb"),
            ("Exit (Esc)", lambda: self.destroy(), "#ff8fa3")
        ]
        for i, (text, cmd, color) in enumerate(buttons):
            b = tk.Button(menu_frame, text=text, command=cmd, width=18, height=2,
                          font=("Segoe UI", 12, "bold"), bg=color, relief="raised", bd=3)
            b.grid(row=0, column=i, padx=8, pady=10)

        # place frame roughly at 25% of screen height in content area
        self.content.create_window(self.SW // 2, int(self.SH * 0.25), window=menu_frame)

        # score display (top-left in content)
        score_frame = tk.Frame(self.content, bg="#3bd9a0")
        self._score_label = tk.Label(score_frame, text=f"Score: {self.score}", font=("Arial", 14, "bold"),
                                     bg="#3bd9a0", fg="white")
        self._level_label = tk.Label(score_frame, text=f"Level: {self.level}", font=("Arial", 12),
                                     bg="#3bd9a0", fg="white")
        self._badge_label = tk.Label(score_frame, text=f"Badge: {self.badge}", font=("Arial", 12),
                                     bg="#3bd9a0", fg="white")
        self._score_label.pack(side="left", padx=8)
        self._level_label.pack(side="left", padx=8)
        self._badge_label.pack(side="left", padx=8)
        self.content.create_window(180, 40, window=score_frame)

    def _animate_header(self):
        # move clouds
        for cg in self.clouds:
            try:
                self.header.move(cg["id"], cg["speed"], 0)
                coords = self.header.coords(cg["id"])
                if coords and coords[0] > self.SW + 100:
                    self.header.move(cg["id"], - (self.SW + 400), random.randint(-10, 10))
            except Exception:
                pass

        # kids running
        for k in self.kids:
            try:
                self.header.move(k["body"], k["speed"], 0)
                self.header.move(k["head"], k["speed"], 0)
                bx1, by1, bx2, by2 = self.header.coords(k["body"])
                if bx1 is not None and bx1 > self.SW + 60:
                    self.header.move(k["body"], - (self.SW + 240), 0)
                    self.header.move(k["head"], - (self.SW + 240), 0)
                bob = math.sin(time.time() * 6 + k["speed"]) * 0.8
                self.header.move(k["body"], 0, bob)
                self.header.move(k["head"], 0, bob)
            except Exception:
                pass

        # trees sway
        for t in self.trees:
            try:
                t["phase"] += 0.04
                sway = math.sin(t["phase"]) * 6
                tx1, ty1, tx2, ty2 = self.header.coords(t["trunk"])
                cx = (tx1 + tx2) / 2
                coords = self.header.coords(t["leaves"])
                if coords:
                    ly1 = coords[1]
                    ly2 = coords[3]
                    self.header.coords(t["leaves"], cx - 60 + sway, ly1, cx + 60 + sway, ly2)
            except Exception:
                pass

        # leaves float
        for lp in self.leaves:
            try:
                self.header.move(lp["id"], lp["dx"], lp["dy"])
                coords = self.header.coords(lp["id"])
                if not coords or coords[1] < 20 or coords[0] < -40 or coords[2] > self.SW + 40:
                    nx = random.randint(10, self.SW - 10)
                    ny = random.randint(int(self.header_h * 0.45), int(self.header_h * 0.85))
                    self.header.coords(lp["id"], nx, ny, nx + 6, ny + 6)
                    lp["dx"] = random.uniform(-0.8, 0.8)
                    lp["dy"] = random.uniform(-1.8, -0.6)
            except Exception:
                pass

        # sun pulse
        try:
            pulse = math.sin(time.time() * 1.2)
            outline_col = "#FF8F00" if pulse > 0 else "#FFB300"
            self.header.itemconfig(self.sun, outline=outline_col)
        except Exception:
            pass

        # title subtle color shift
        try:
            g = int(80 + 40 * (1 + math.sin(time.time() * 0.7)) / 2)
            g = max(0, min(200, g))
            color = f"#{0:02x}{g:02x}{34:02x}"
            self.header.itemconfig(self.title_text, fill=color)
        except Exception:
            pass

        self.after(36, self._animate_header)

    # Score & level utilities
    def _update_score_display(self):
        try:
            self._score_label.config(text=f"Score: {self.score}")
            self._level_label.config(text=f"Level: {self.level}")
            self._badge_label.config(text=f"Badge: {self.badge}")
        except Exception:
            pass

    def _add_score(self, points):
        self.score += points
        if self.score < 30:
            self.level, self.badge = "Beginner", "Eco Starter"
        elif self.score < 80:
            self.level, self.badge = "Intermediate", "Eco Warrior"
        else:
            self.level, self.badge = "Advanced", "Eco Hero"
        self._update_score_display()

    # ----------------- Launchers for each game window -----------------
    def _open_puzzle(self):
        PuzzleWindow(self, self._add_score)

    def _open_sorting(self):
        SortingWindow(self, self._add_score)

    def _open_memory(self):
        MemoryWindow(self, self._add_score)

    def _open_quiz(self):
        QuizWindow(self, self._add_score)

    def _open_trash(self):
        TrashCatchWindow(self, self._add_score)


# ----------------- Puzzle Game -----------------


class PuzzleWindow(tk.Toplevel):
    def __init__(self, parent: EnvGamesApp, score_callback):
        super().__init__(parent)
        self.parent = parent
        self.score_callback = score_callback
        self.title("Puzzle Match")
        w = int(parent.SW * 0.7)
        h = int(parent.SH * 0.7)
        self.geometry(f"{w}x{h}+{int(parent.SW*0.15)}+{int(parent.SH*0.15)}")
        self.configure(bg="#f0fff4")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="#f0fff4")
        self.canvas.pack(fill="both", expand=True)
        create_gradient(self.canvas, 0, 0, w, h, ["#ffeaa7", "#fdcb6e", "#e17055"], 'vertical')

        tk.Label(self.canvas, text="Puzzle Match", font=("Arial", 20, "bold"), bg="#fdcb6e").pack(pady=10)

        self.pairs = {"Tree": "Gives oxygen", "River": "Source of water", "Recycle": "Reuse materials", "Sun": "Gives energy", "Soil": "Supports plants"}
        self.words = list(self.pairs.keys())
        self.meanings = list(self.pairs.values())
        random.shuffle(self.words)
        random.shuffle(self.meanings)

        self.selected = None
        self.word_buttons = []
        self.meaning_buttons = []

        # left words
        for i, w_text in enumerate(self.words):
            b = tk.Button(self.canvas, text=w_text, width=18, font=("Arial", 12, "bold"), bg="#74b9ff",
                          command=lambda w_text=w_text: self._select_word(w_text))
            self.canvas.create_window(200, 140 + i * 68, window=b)
            self.word_buttons.append(b)

        # right meanings
        for i, m in enumerate(self.meanings):
            mb = tk.Button(self.canvas, text=m, width=36, font=("Arial", 11), bg="#55efc4",
                           command=lambda m=m: self._try_match(m))
            self.canvas.create_window(700, 140 + i * 68, window=mb)
            self.meaning_buttons.append(mb)

        self.status = tk.Label(self.canvas, text="Select a word then a meaning", bg="#fdcb6e")
        self.canvas.create_window(w // 2, h - 80, window=self.status)

        tk.Button(self.canvas, text="Back", command=self.destroy, bg="#ff7675").place(x=20, y=h - 60)

    def _select_word(self, w_text):
        self.selected = w_text
        self.status.config(text=f"Selected: {w_text}")

    def _try_match(self, meaning):
        if not self.selected:
            self.status.config(text="Select a word first!")
            return
        if self.pairs.get(self.selected) == meaning:
            self.status.config(text="Correct! +10")
            try:
                self.score_callback(10)
            except Exception:
                pass
            spawn_confetti(self.canvas, 550, 200, n=22)
            # disable matched
            for b in self.word_buttons:
                if b.cget("text") == self.selected:
                    b.config(state="disabled", bg="#b2bec3")
            for b in self.meaning_buttons:
                if b.cget("text") == meaning:
                    b.config(state="disabled", bg="#b2bec3")
        else:
            self.status.config(text="Wrong. Try again.")
        self.selected = None


# ----------------- Sorting (Drag & Drop) -----------------


class SortingWindow(tk.Toplevel):
    def __init__(self, parent: EnvGamesApp, score_callback):
        super().__init__(parent)
        self.parent = parent
        self.score_callback = score_callback
        self.title("Sorting Game")
        w = int(parent.SW * 0.66)
        h = int(parent.SH * 0.72)
        self.geometry(f"{w}x{h}+{int(parent.SW*0.17)}+{int(parent.SH*0.14)}")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="#dfe6e9")
        self.canvas.pack(fill="both", expand=True)
        create_gradient(self.canvas, 0, 0, w, h, ["#dfe6e9", "#b2bec3", "#636e72"], 'vertical')

        tk.Label(self.canvas, text="Sorting Game", font=("Arial", 20, "bold"), bg="#b2bec3").pack(pady=10)

        # bins
        self.bins = {
            "Recycle": self.canvas.create_rectangle(80, h - 220, 260, h - 80, fill="#74b9ff", outline=""),
            "Compost": self.canvas.create_rectangle(320, h - 220, 500, h - 80, fill="#00b894", outline=""),
            "Trash": self.canvas.create_rectangle(560, h - 220, 740, h - 80, fill="#ff7675", outline="")
        }
        self.canvas.create_text(170, h - 240, text="Recycle", font=("Arial", 12, "bold"))
        self.canvas.create_text(410, h - 240, text="Compost", font=("Arial", 12, "bold"))
        self.canvas.create_text(650, h - 240, text="Trash", font=("Arial", 12, "bold"))

        items = [
            ("Plastic Bottle", "Recycle"),
            ("Banana Peel", "Compost"),
            ("Soda Can", "Recycle"),
            ("Apple Core", "Compost"),
            ("Chip Bag", "Trash"),
            ("Glass Jar", "Recycle"),
        ]
        random.shuffle(items)
        self.items = []
        base_x = 140
        base_y = 120
        gapx = 220
        gapy = 120
        for i, (name, cat) in enumerate(items):
            x = base_x + (i % 3) * gapx
            y = base_y + (i // 3) * gapy
            rect = self.canvas.create_rectangle(x - 80, y - 28, x + 80, y + 28, fill="#fdcb6e", outline="")
            txt = self.canvas.create_text(x, y, text=name, font=("Arial", 10))
            self.items.append({"rect": rect, "text": txt, "name": name, "cat": cat, "pos": (x, y), "done": False})

        self.dragging = None
        self.canvas.bind("<Button-1>", self._start_drag)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._drop)

        tk.Button(self.canvas, text="Back", command=self.destroy, bg="#ff7675").place(x=20, y=h - 60)

    def _start_drag(self, event):
        # pick last/topmost item first
        for it in reversed(self.items):
            if it["done"]:
                continue
            coords = self.canvas.coords(it["rect"])
            if not coords:
                continue
            x1, y1, x2, y2 = coords
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.dragging = it
                break

    def _drag(self, event):
        if not self.dragging:
            return
        x = event.x
        y = event.y
        x1, y1, x2, y2 = self.canvas.coords(self.dragging["rect"])
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        dx = x - cx
        dy = y - cy
        self.canvas.move(self.dragging["rect"], dx, dy)
        self.canvas.move(self.dragging["text"], dx, dy)

    def _drop(self, event):
        if not self.dragging:
            return
        x1, y1, x2, y2 = self.canvas.coords(self.dragging["rect"])
        cx = (x1 + x2) / 2
        cy = (y1 + y2) / 2
        placed = False
        for name, bin_id in self.bins.items():
            bx1, by1, bx2, by2 = self.canvas.coords(bin_id)
            if bx1 <= cx <= bx2 and by1 <= cy <= by2:
                placed = True
                if name == self.dragging["cat"]:
                    try:
                        self.score_callback(12)
                    except Exception:
                        pass
                    spawn_confetti(self.canvas, cx, cy, n=20)
                    self.canvas.itemconfig(self.dragging["rect"], fill="#00b894")
                    try:
                        self.canvas.delete(self.dragging["text"])
                    except Exception:
                        pass
                    self.canvas.create_text(cx, cy, text="✓", font=("Arial", 16, "bold"), fill="white")
                    self.dragging["done"] = True
                else:
                    px, py = self.dragging["pos"]
                    self.canvas.coords(self.dragging["rect"], px - 80, py - 28, px + 80, py + 28)
                    self.canvas.coords(self.dragging["text"], px, py)
                break
        if not placed:
            px, py = self.dragging["pos"]
            self.canvas.coords(self.dragging["rect"], px - 80, py - 28, px + 80, py + 28)
            self.canvas.coords(self.dragging["text"], px, py)
        self.dragging = None


# ----------------- Memory Match -----------------


class MemoryWindow(tk.Toplevel):
    def __init__(self, parent: EnvGamesApp, score_callback):
        super().__init__(parent)
        self.parent = parent
        self.score_callback = score_callback
        self.title("Memory Match")
        w = int(parent.SW * 0.6)
        h = int(parent.SH * 0.65)
        self.geometry(f"{w}x{h}+{int(parent.SW*0.2)}+{int(parent.SH*0.175)}")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="#fab1a0")
        self.canvas.pack(fill="both", expand=True)
        create_gradient(self.canvas, 0, 0, w, h, ["#fab1a0", "#e17055", "#d63031"], 'vertical')

        tk.Label(self.canvas, text="Memory Match", font=("Arial", 20, "bold"), bg="#e17055").pack(pady=10)

        symbols = ["T", "T", "S", "S", "W", "W", "R", "R", "A", "A", "B", "B"]
        random.shuffle(symbols)
        self.cards = []
        self.flipped = []
        self.matches = 0

        cols = 4
        rows = 3
        start_x = 160
        start_y = 140
        gap_x = 160
        gap_y = 140
        for i in range(12):
            r = i // cols
            c = i % cols
            x = start_x + c * gap_x
            y = start_y + r * gap_y
            rect = self.canvas.create_rectangle(x - 40, y - 40, x + 40, y + 40, fill="#74b9ff", outline="")
            txt = self.canvas.create_text(x, y, text="?", font=("Arial", 20, "bold"))
            card = {"rect": rect, "text": txt, "symbol": symbols[i], "matched": False}
            self.cards.append(card)

        self.canvas.bind("<Button-1>", self._on_click)
        tk.Button(self.canvas, text="Back", command=self.destroy, bg="#ff7675").place(x=20, y=h - 60)

    def _on_click(self, event):
        for card in self.cards:
            if card["matched"]:
                continue
            x1, y1, x2, y2 = self.canvas.coords(card["rect"])
            if x1 <= event.x <= x2 and y1 <= event.y <= y2 and card not in self.flipped:
                if len(self.flipped) < 2:
                    self.canvas.itemconfig(card["text"], text=card["symbol"])
                    self.flipped.append(card)
                    if len(self.flipped) == 2:
                        self.after(700, self._check)

    def _check(self):
        if len(self.flipped) < 2:
            self.flipped = []
            return
        c1, c2 = self.flipped
        if c1["symbol"] == c2["symbol"]:
            c1["matched"] = True
            c2["matched"] = True
            self.canvas.itemconfig(c1["rect"], fill="#00b894")
            self.canvas.itemconfig(c2["rect"], fill="#00b894")
            self.matches += 1
            try:
                self.score_callback(8)
            except Exception:
                pass
            spawn_confetti(self.canvas, 450, 300, n=16)
            if self.matches == 6:
                try:
                    self.score_callback(20)
                except Exception:
                    pass
                messagebox.showinfo("Well done!", "You matched all pairs!")
        else:
            for c in self.flipped:
                self.canvas.itemconfig(c["text"], text="?")
        self.flipped = []


# ----------------- Quiz Window -----------------


class QuizWindow(tk.Toplevel):
    def __init__(self, parent: EnvGamesApp, score_callback):
        super().__init__(parent)
        self.parent = parent
        self.score_callback = score_callback
        self.title("Eco Quiz")
        w = int(parent.SW * 0.45)
        h = int(parent.SH * 0.5)
        self.geometry(f"{w}x{h}+{int(parent.SW*0.275)}+{int(parent.SH*0.25)}")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="#a29bfe")
        self.canvas.pack(fill="both", expand=True)
        create_gradient(self.canvas, 0, 0, w, h, ["#a29bfe", "#6c5ce7", "#5c4dbb"], 'vertical')

        tk.Label(self.canvas, text="Eco Quiz", font=("Arial", 20, "bold"), bg="#6c5ce7").pack(pady=10)

        self.questions = [
            {"q": "Which gas do trees absorb?", "a": ["Oxygen", "CO2", "Nitrogen"], "correct": "CO2"},
            {"q": "Which is renewable energy?", "a": ["Coal", "Solar", "Petrol"], "correct": "Solar"},
            {"q": "How to save water?", "a": ["Long showers", "Fix leaks", "Wash car daily"], "correct": "Fix leaks"},
        ]
        random.shuffle(self.questions)
        self.current = 0
        self.local_score = 0

        self.q_label = tk.Label(self.canvas, text="", font=("Arial", 14), bg="#6c5ce7", wraplength=500)
        self.canvas.create_window(w // 2, 120, window=self.q_label)

        self.choice_buttons = []
        for i in range(3):
            b = tk.Button(self.canvas, text="", width=30, font=("Arial", 11), command=lambda idx=i: self._choose(idx))
            self.canvas.create_window(w // 2, 200 + i * 70, window=b)
            self.choice_buttons.append(b)

        self._show_question()
        tk.Button(self.canvas, text="Back", command=self.destroy, bg="#ff7675").place(x=20, y=h - 60)

    def _show_question(self):
        if self.current >= len(self.questions):
            messagebox.showinfo("Quiz Complete", f"Score: {self.local_score}/{len(self.questions)}")
            try:
                self.score_callback(self.local_score * 5)
            except Exception:
                pass
            self.destroy()
            return
        q = self.questions[self.current]
        self.q_label.config(text=q["q"])
        options = q["a"][:]
        random.shuffle(options)
        for i, opt in enumerate(options):
            self.choice_buttons[i].config(text=opt, bg="#dfe6e9")

    def _choose(self, idx):
        selected = self.choice_buttons[idx].cget("text")
        correct = self.questions[self.current]["correct"]
        if selected == correct:
            self.choice_buttons[idx].config(bg="#00b894")
            self.local_score += 1
            spawn_confetti(self.canvas, self.winfo_width() // 2, 200 + idx * 70, n=10)
        else:
            self.choice_buttons[idx].config(bg="#ff7675")
            # reveal correct
            for b in self.choice_buttons:
                if b.cget("text") == correct:
                    b.config(bg="#00b894")
        self.current += 1
        self.after(900, self._show_question)


# ----------------- Trash Catch (playable) -----------------


class TrashCatchWindow(tk.Toplevel):
    def __init__(self, parent: EnvGamesApp, score_callback):
        super().__init__(parent)
        self.parent = parent
        self.score_callback = score_callback
        self.title("Trash Catch")
        w = int(parent.SW * 0.6)
        h = int(parent.SH * 0.6)
        self.geometry(f"{w}x{h}+{int(parent.SW*0.2)}+{int(parent.SH*0.2)}")
        self.resizable(False, False)

        self.canvas = tk.Canvas(self, bg="#fffbe6")
        self.canvas.pack(fill="both", expand=True)
        tk.Label(self.canvas, text="Trash Catch — use Left/Right keys", font=("Helvetica", 14, "bold"), bg="#fffbe6").pack()

        # basket
        self.basket_w = 120
        bx = (w // 2) - (self.basket_w // 2)
        self.basket = self.canvas.create_rectangle(bx, h - 80, bx + self.basket_w, h - 40, fill="#8d6e63")
        self.items = []
        self.is_running = True
        self.score = 0

        # bind keys to this toplevel (ensure focus)
        self.focus_set()
        self.bind("<Left>", lambda e: self._move_basket(-30))
        self.bind("<Right>", lambda e: self._move_basket(30))

        self.score_text = self.canvas.create_text(80, 30, text="Score: 0", font=("Arial", 20, "bold"))

        self._spawn_loop()
        self._update_loop()
        tk.Button(self.canvas, text="Back", command=self._close, bg="#ff7675").place(x=20, y=h - 60)

    def _move_basket(self, dx):
        try:
            self.canvas.move(self.basket, dx, 0)
            x1, y1, x2, y2 = self.canvas.coords(self.basket)
            w = self.canvas.winfo_width() or 800
            if x1 < 0:
                self.canvas.coords(self.basket, 0, y1, self.basket_w, y2)
            if x2 > w:
                self.canvas.coords(self.basket, w - self.basket_w, y1, w, y2)
        except Exception:
            pass

    def _spawn_loop(self):
        if not self.is_running:
            return
        x = random.randint(50, max(100, self.canvas.winfo_width() - 50))
        # fallback to simple colored oval (avoiding emoji issues)
        color = random.choice(["#ff7675", "#ff9f43", "#55efc4", "#74b9ff"])
        item = self.canvas.create_oval(x - 12, 20, x + 12, 44, fill=color, outline="")
        self.items.append(item)
        self.after(1400, self._spawn_loop)

    def _update_loop(self):
        if not self.is_running:
            return
        for item in list(self.items):
            try:
                self.canvas.move(item, 0, 6)
                bbox = self.canvas.bbox(item)
                if not bbox:
                    continue
                x1, y1, x2, y2 = bbox
                bx1, by1, bx2, by2 = self.canvas.coords(self.basket)
                if y2 >= by1 and bx1 < x1 < bx2:
                    # caught
                    self.score += 1
                    try:
                        self.score_callback(8)
                    except Exception:
                        pass
                    spawn_confetti(self.canvas, (x1 + x2) / 2, by1 - 10, n=12)
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
                    if item in self.items:
                        self.items.remove(item)
                    self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                elif y1 > self.canvas.winfo_height() + 20:
                    # missed
                    try:
                        self.canvas.delete(item)
                    except Exception:
                        pass
                    if item in self.items:
                        self.items.remove(item)
            except Exception:
                pass
        self.after(60, self._update_loop)

    def _close(self):
        self.is_running = False
        try:
            self.destroy()
        except Exception:
            pass


# ----------------- Run app -----------------


if __name__ == "__main__":
    app = EnvGamesApp()
    app.mainloop()
