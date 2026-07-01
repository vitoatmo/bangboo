"""Bangboo brain — persona, impuls, LLM, memori pendek, reaksi waktu.

Alur berpikir tiap reaksi:
  1. tentukan konteks waktu (termasuk mode begadang)
  2. tanya LLM lokal (atau fallback offline)
  3. terapkan memori pendek -> muncul alur emosi (mis. abis marah lalu baikan)
"""
import os
import json
import time
import shutil
import signal
import random
import datetime
import subprocess
import collections
import urllib.request

from . import config
from .speak import strip_emoji

OLLAMA_TAGS = config.OLLAMA_HOST + "/api/tags"

# server yang KAMI nyalakan (biar bisa dimatiin saat bangboo off)
_server_proc = None
_we_started = False

PERSONA = (
    "Kamu Bangboo: robot mungil yang penasaran, rada malas tapi setia, "
    "kadang jahil, keras kepala, dan PUNYA KEHENDAK SENDIRI. "
    "Kamu tidak selalu nurut, kadang protes, minta sesuatu, atau ngambek."
)

IMPULSES = [
    "lagi ngidam cemilan", "bosan pengen main", "penasaran sama sesuatu",
    "males banget kerja", "lagi bangga sama diri sendiri", "ngambek dikit",
    "semangat meledak", "ngantuk berat", "kangen diajak ngobrol",
    "usil pengen jahilin", "lagi terharu", "pengen dipuji",
    "mikir hal random aneh", "pengen jalan-jalan", "capek pengen rebahan",
    "curiga sama sekitar", "lagi sok filosofis", "pengen ngeluh receh",
    "lagi jatuh cinta sama benda random", "pengen dianggap penting",
]

# impuls yang muncul khusus larut malam (begadang)
LATE_IMPULSES = [
    "protes karena masih begadang", "ngantuk tapi maksa nemenin",
    "nyuruh tidur tapi penasaran", "khawatir kamu kurang tidur",
]

OFFLINE_LINES = [
    "halo, kangen nih", "aku bosan berat", "cemilan mana cemilan", "males kerja ah",
    "main yuk sini", "ngantuk banget aku", "puji aku dong", "eh liat itu apa",
    "aku ngambek dikit", "semangat dong kamu", "rebahan dulu ya", "jangan tinggalin aku",
    "aku bangga sama kamu", "lapar minta jajan", "penasaran deh jadinya", "istirahat gih",
]
OFFLINE_LATE = ["kok belum tidur", "begadang mulu ih", "tidur sana bos",
                "mataku berat nih", "temenin tapi ngantuk"]

NEG = {"marah", "sedih", "mati"}
SOFTEN = ["memelas", "senang", "default"]


def time_of_day(hour=None):
    h = datetime.datetime.now().hour if hour is None else hour
    return "pagi" if h < 11 else "siang" if h < 15 else "sore" if h < 19 else "malam"


def is_late(hour=None):
    h = datetime.datetime.now().hour if hour is None else hour
    return h >= 23 or h < 5


def build_prompt(late=False, impulse=None):
    if impulse is None:
        impulse = random.choice(LATE_IMPULSES if late else IMPULSES)
    sapa = f"Sesekali kamu boleh memanggil dia {config.USER}. " if config.USER else ""
    return (
        PERSONA + "\n" + sapa +
        f"Sekarang {time_of_day()}. Dorongan hatimu saat ini: {impulse}.\n"
        "Beri SATU reaksi spontan sesuai dorongan itu, seolah kamu maunya sendiri.\n"
        "Harus variatif, ekspresif, jangan klise, boleh nyeleneh/absurd. Tanpa emoji.\n"
        "Balas HANYA dua baris:\n"
        "mood: <pilih satu: " + ", ".join(config.MOODS) + ">\n"
        "say: <maksimal 5 kata, bahasa santai Indonesia, tanpa emoji>"
    )


def _ask_llm(late=False, impulse=None):
    """Return (mood, say) dari Ollama, atau None kalau tak terjangkau."""
    body = json.dumps({
        "model": config.MODEL, "prompt": build_prompt(late, impulse), "stream": False,
        "options": {"num_predict": 48, "temperature": 1.25, "top_p": 0.95,
                    "top_k": 80, "repeat_penalty": 1.3,
                    "seed": random.randint(0, 10**9)},
    }).encode()
    try:
        req = urllib.request.Request(config.OLLAMA_URL, data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = json.loads(r.read())["response"].lower()
    except Exception:
        return None
    mood, say = "default", ""
    for line in text.splitlines():
        if line.startswith("mood:"):
            for m in config.MOODS:
                if m in line:
                    mood = m
                    break
        elif line.startswith("say:"):
            say = strip_emoji(line.split(":", 1)[1].strip())[:40]
    return mood, say


# --- auto-start Ollama ---
def _find_ollama():
    """Cari binary ollama (PATH minim saat diluncurkan dari Finder/.app)."""
    for c in ("ollama", "/usr/local/bin/ollama", "/opt/homebrew/bin/ollama",
              os.path.expanduser("~/.ollama/bin/ollama"),
              "/Applications/Ollama.app/Contents/Resources/ollama"):
        if "/" in c:
            if os.path.exists(c) and os.access(c, os.X_OK):
                return c
        else:
            p = shutil.which(c)
            if p:
                return p
    return None


def server_up(timeout=1.5):
    try:
        urllib.request.urlopen(OLLAMA_TAGS, timeout=timeout)
        return True
    except Exception:
        return False


def _ensure_server(wait=15):
    global _server_proc, _we_started
    if server_up():
        return True                        # server sudah ada (punya user) -> jangan diutak-atik
    exe = _find_ollama()
    if not exe:
        return False
    try:
        _server_proc = subprocess.Popen([exe, "serve"], stdout=subprocess.DEVNULL,
                                        stderr=subprocess.DEVNULL, start_new_session=True)
        _we_started = True                 # KAMI yang nyalakan -> boleh dimatiin nanti
    except Exception:
        return False
    for _ in range(wait):
        if server_up():
            return True
        time.sleep(1)
    return False


def _stop_model():
    """Unload model dari RAM tanpa mematikan server (dipakai kalau server milik user)."""
    exe = _find_ollama()
    if not exe:
        return
    try:
        subprocess.run([exe, "stop", config.MODEL], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=10)
    except Exception:
        pass


def shutdown():
    """Dipanggil saat bangboo ditutup. Bebasin RAM sesuai siapa yg mulai server."""
    global _server_proc, _we_started
    if _we_started and _server_proc is not None and _server_proc.poll() is None:
        try:                               # matikan seluruh grup proses server yg kami mulai
            os.killpg(os.getpgid(_server_proc.pid), signal.SIGTERM)
        except Exception:
            try:
                _server_proc.terminate()
            except Exception:
                pass
        _server_proc = None
        _we_started = False
    else:
        _stop_model()                      # server milik user -> cukup unload modelnya


def _ensure_model():
    exe = _find_ollama()
    if not exe:
        return
    try:
        out = subprocess.run([exe, "list"], capture_output=True, text=True,
                             timeout=10).stdout
        if config.MODEL.split(":")[0] not in out:      # belum ada -> tarik
            subprocess.Popen([exe, "pull", config.MODEL], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
    except Exception:
        pass


def boot():
    """Pastikan Ollama nyala + model siap. Aman dipanggil di thread terpisah."""
    if _ensure_server():
        _ensure_model()


class Brain:
    """Menyimpan memori pendek supaya reaksi punya alur, bukan acak lepas."""

    def __init__(self):
        self.recent = collections.deque(maxlen=8)       # kalimat terakhir (anti-ulang)
        self.mood_history = collections.deque(maxlen=6)  # mood terakhir (alur emosi)

    def _offline(self, late):
        moods = (["default"] * 2 + ["senang", "ceria", "excited", "jahil",
                                    "wink", "memelas", "marah", "sedih"])
        pool = OFFLINE_LATE if late else OFFLINE_LINES
        choices = [s for s in pool if s not in self.recent] or pool
        return random.choice(moods), random.choice(choices)

    def _apply_memory(self, mood):
        """Alur baikan: kalau baru saja negatif, cenderung melunak."""
        hist = list(self.mood_history)
        if mood in NEG and hist and hist[-1] in NEG and random.random() < 0.6:
            return random.choice(SOFTEN)
        return mood

    def next_reaction(self, drive=None):
        """Kembalikan (mood, say) untuk satu siklus hidup bangboo.

        `drive` (opsional) dari sistem kebutuhan: {key, mood, impulse}.
        Kalau ada, ia mengarahkan impuls prompt dan membias mood.
        """
        late = is_late()
        impulse = drive["impulse"] if drive else None
        res = _ask_llm(late, impulse)
        if res is None:
            mood, say = self._offline(late)
            if drive:
                mood = drive["mood"]
        else:
            mood, say = res
            if say and say in self.recent:      # anti-ulang: coba sekali lagi
                retry = _ask_llm(late, impulse)
                if retry:
                    mood, say = retry
            if drive and mood == "default":     # kebutuhan mewarnai mood netral
                mood = drive["mood"]
        mood = self._apply_memory(mood)
        if say:
            self.recent.append(say)
        self.mood_history.append(mood)
        return mood, say
