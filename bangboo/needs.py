"""Bangboo needs — kebutuhan/drive yang naik seiring waktu.

Tiap kebutuhan 0..100. Naik pelan tiap tick. Kalau ada yang mendesak
(>= NEED_URGENT), dia bisa jadi penggerak reaksi: menentukan mood +
memberi impuls spesifik ke otak. Interaksi (elus/kasih makan) menurunkannya.
"""
import random

from . import config

# drift tiap tick (poin per ~8 detik)
DRIFT = {"lapar": 6, "bosan": 7, "ngantuk": 4, "manja": 5}

# mood dominan saat kebutuhan mendesak
MOOD = {"lapar": "memelas", "bosan": "datar", "ngantuk": "datar", "manja": "memelas"}

# impuls yang dikirim ke otak saat kebutuhan mendesak
IMPULSE = {
    "lapar": "lapar banget pengen jajan",
    "bosan": "bosan berat pengen diajak main",
    "ngantuk": "ngantuk berat pengen merem",
    "manja": "kangen pengen diperhatiin",
}

PET_LINES = ["hehe geli", "aku suka dielus", "lagi manja nih", "eh enak juga", "lagi lagi dong"]
FEED_LINES = ["nyam nyam enak", "makasih jajannya", "kenyang deh", "mau lagi dong", "enak banget ini"]


class Needs:
    def __init__(self):
        self.n = {"lapar": 40, "bosan": 45, "ngantuk": 30, "manja": 40}
        # sedikit acak biar tiap sesi beda
        for k in self.n:
            self.n[k] = _clamp(self.n[k] + random.randint(-10, 10))

    def tick(self):
        for k, d in DRIFT.items():
            self.n[k] = _clamp(self.n[k] + d + random.randint(-2, 2))

    def drive(self):
        """Kebutuhan paling mendesak jadi penggerak, peluang ~ levelnya.

        Return dict {key, mood, impulse} atau None kalau belum ada yang urgent.
        """
        urgent = [(k, v) for k, v in self.n.items() if v >= config.NEED_URGENT]
        if not urgent:
            return None
        k, v = max(urgent, key=lambda kv: kv[1])
        if random.random() < min(0.9, v / 100.0):
            return {"key": k, "mood": MOOD[k], "impulse": IMPULSE[k]}
        return None

    def relieve(self, key, amount=15):
        """Mengungkapkan kebutuhan sedikit melegakan (biar tak dominan terus)."""
        if key in self.n:
            self.n[key] = _clamp(self.n[key] - amount)

    # --- interaksi ---
    def pet(self):
        self.n["manja"] = _clamp(self.n["manja"] - 35)
        self.n["bosan"] = _clamp(self.n["bosan"] - 20)
        return "senang", random.choice(PET_LINES)

    def feed(self):
        self.n["lapar"] = _clamp(self.n["lapar"] - 40)
        return "ceria", random.choice(FEED_LINES)


def _clamp(v):
    return max(0, min(100, v))
