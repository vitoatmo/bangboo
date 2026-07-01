#!/usr/bin/env python3
"""Bangboo — desktop companion mungil yang hidup sendiri.

Jalankan:  python3 main.py

Kontrol:
  drag tengah   = pindahin window
  drag pojok    = resize (semua sudut)
  Esc / 2x klik = tutup

LLM (opsional, biar makin pinter):
  ollama serve
  ollama pull gemma2:2b
Kalau Ollama mati, bangboo tetap hidup pakai reaksi offline.
"""
import atexit
import tkinter as tk

from bangboo import config
from bangboo import mac
from bangboo import brain
from bangboo.face import Face


def main():
    root = tk.Tk()
    root.title("Bangboo")
    root.overrideredirect(True)          # frameless — cuma wajahnya
    root.attributes("-topmost", True)    # ngambang di atas window lain
    root.geometry(f"{config.WIN_W}x{config.WIN_H}+120+120")
    mac.set_dock_icon()                  # ganti ikon Dock (roket Python -> bangboo)
    Face(root)

    atexit.register(brain.shutdown)      # jaring pengaman: matikan LLM saat proses berakhir
    try:
        root.mainloop()
    finally:
        brain.shutdown()                 # bangboo off -> LLM off, RAM lega


if __name__ == "__main__":
    main()
