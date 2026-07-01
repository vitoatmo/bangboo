"""Bangboo face — window tkinter frameless: gerak, resize, kedip, render.

Menyatukan aset mata (eyes) + otak (brain) + bahasa (speak) jadi satu wajah
yang hidup sendiri.
"""
import queue
import random
import threading
import tkinter as tk

from . import config
from . import eyes
from .brain import Brain, boot
from .needs import Needs
from .speak import strip_emoji, booify


class Face:
    def __init__(self, root):
        self.root = root
        self.cv = tk.Canvas(root, width=config.WIN_W, height=config.WIN_H,
                            bg=config.BG_FACE, highlightthickness=0)
        self.cv.pack(fill="both", expand=True)

        # state
        self.brain = Brain()
        self.needs = Needs()
        self.q = queue.Queue()
        self.current = "default"
        self.say = ""
        self.boo = ""
        self.g = eyes.compute_geom(config.WIN_W, config.WIN_H)

        # interaksi
        self._resizing = False
        self._moved = False
        self._edges = (False, False, False, False)
        self._dx = self._dy = 0
        self.cv.bind("<Button-1>", self._start_drag)
        self.cv.bind("<B1-Motion>", self._drag)
        self.cv.bind("<ButtonRelease-1>", self._on_release)     # klik singkat = elus
        self.cv.bind("<Button-2>", lambda e: self._feed())      # klik kanan = kasih makan
        self.cv.bind("<Button-3>", lambda e: self._feed())
        self.cv.bind("<Motion>", self._hover)
        self.cv.bind("<Double-Button-1>", lambda e: root.destroy())
        root.bind("<Escape>", lambda e: root.destroy())
        root.bind("<Configure>", lambda e: self._on_configure())

        # nyalakan Ollama + siapkan model di background (tak nge-block wajah)
        threading.Thread(target=boot, daemon=True).start()

        self.render()
        self.blink_loop()
        self.think_loop()
        self.need_loop()
        self.poll_queue()

    # --- geometry ---
    def _recalc(self):
        w = self.cv.winfo_width()
        h = self.cv.winfo_height()
        w = w if w > 10 else config.WIN_W
        h = h if h > 10 else config.WIN_H
        self.g = eyes.compute_geom(w, h)

    def _on_configure(self):
        self._recalc()
        self.render()

    # --- move / resize (semua sudut) ---
    def _edges_at(self, x, y):
        m, g = config.EDGE_MARGIN, self.g
        return (x < m, y < m, x > g.w - m, y > g.h - m)  # left, top, right, bottom

    def _start_drag(self, e):
        self._edges = self._edges_at(e.x, e.y)
        self._resizing = any(self._edges)
        self._moved = False
        self._ox, self._oy = self.root.winfo_x(), self.root.winfo_y()
        self._ow, self._oh = self.g.w, self.g.h
        self._px0, self._py0 = self.root.winfo_pointerx(), self.root.winfo_pointery()
        self._dx, self._dy = e.x, e.y

    def _drag(self, e):
        self._moved = True
        if self._resizing:
            dx = self.root.winfo_pointerx() - self._px0
            dy = self.root.winfo_pointery() - self._py0
            left, top, right, bottom = self._edges
            x, y, w, h = self._ox, self._oy, self._ow, self._oh
            if right:
                w = self._ow + dx
            if bottom:
                h = self._oh + dy
            if left:
                w = max(config.MIN_W, self._ow - dx)
                x = self._ox + (self._ow - w)
            if top:
                h = max(config.MIN_H, self._oh - dy)
                y = self._oy + (self._oh - h)
            w = max(config.MIN_W, int(w)); h = max(config.MIN_H, int(h))
            self.root.geometry(f"{w}x{h}+{int(x)}+{int(y)}")
        else:
            x = self.root.winfo_pointerx() - self._dx
            y = self.root.winfo_pointery() - self._dy
            self.root.geometry(f"+{x}+{y}")

    def _hover(self, e):
        left, top, right, bottom = self._edges_at(e.x, e.y)
        if top and left:
            cur = "top_left_corner"
        elif top and right:
            cur = "top_right_corner"
        elif bottom and left:
            cur = "bottom_left_corner"
        elif bottom and right:
            cur = "bottom_right_corner"
        else:
            cur = "arrow"
        self.cv.config(cursor=cur)

    # --- interaksi ---
    def _on_release(self, e):
        # klik singkat (tak digeser, bukan di sudut) = elus
        if not self._resizing and not self._moved:
            self._pet()

    def _pet(self):
        mood, say = self.needs.pet()
        self.set_mood(mood, say)

    def _feed(self):
        mood, say = self.needs.feed()
        self.set_mood(mood, say)

    # --- render ---
    def render(self, eyes_name=None):
        self.cv.delete("all")
        eyes.draw(self.cv, eyes_name or self.current, self.g)
        if self.boo:
            self.cv.create_text(self.g.w / 2, self.g.h - 46, text=self.boo,
                                fill=config.GREEN, font=("Helvetica", 15, "bold"))
        if self.say:
            self.cv.create_text(self.g.w / 2, self.g.h - 22, text=f"( {self.say} )",
                                fill=config.DIM, font=("Helvetica", 12))

    def set_mood(self, mood, say=None):
        self.current = mood if mood in config.MOODS else "default"
        if say is not None:
            self.say = strip_emoji(say)
            self.boo = booify(self.say) if self.say else ""
        self.render()

    # --- loops ---
    def blink_loop(self):
        if self.current not in config.NO_BLINK:
            keep = self.current
            self.render(eyes_name="datar")
            self.root.after(config.BLINK_HOLD,
                            lambda: self.render() if self.current == keep else None)
        self.root.after(random.randint(config.BLINK_MIN, config.BLINK_MAX),
                        self.blink_loop)

    def need_loop(self):
        self.needs.tick()
        self.root.after(config.NEED_TICK_MS, self.need_loop)

    def think_loop(self):
        drive = self.needs.drive()          # kebutuhan mendesak jadi penggerak
        threading.Thread(target=self._worker, args=(drive,), daemon=True).start()
        if drive:                           # mengungkapkannya sedikit melegakan
            self.needs.relieve(drive["key"])
        self.root.after(random.randint(config.THINK_MIN, config.THINK_MAX),
                        self.think_loop)

    def _worker(self, drive):
        self.q.put(self.brain.next_reaction(drive))

    def poll_queue(self):
        try:
            while True:
                mood, say = self.q.get_nowait()
                self.set_mood(mood, say)
        except queue.Empty:
            pass
        self.root.after(config.POLL_MS, self.poll_queue)
