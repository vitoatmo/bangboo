"""Bangboo config — palette, geometri, model, moods, timings.

Nilai yang mungkin ingin dipersonalisasi dibaca dari environment variable
(lihat .env.example). Semua punya default aman, jadi repo tetap jalan tanpa env.
"""
import os


def _load_dotenv():
    """Muat file .env di root repo ke environment (tanpa dependency)."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(root, ".env")
    if not os.path.exists(path):
        return
    try:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())
    except Exception:
        pass


_load_dotenv()

# --- personalisasi via env ---
# nama pemakai; kalau diisi, bangboo bisa memanggilmu. Default: netral.
USER = os.getenv("BANGBOO_USER", "").strip()

# --- palette (bisa di-override lewat env) ---
GREEN = os.getenv("BANGBOO_COLOR", "#B4D63C")
DIM = os.getenv("BANGBOO_COLOR_DIM", "#6f7d33")
BG_FACE = os.getenv("BANGBOO_BG", "#1c1c20")

# --- window (design dasar; geometri diskalakan relatif ke ini) ---
WIN_W, WIN_H = 340, 230
BASE_W, BASE_H = 340, 230
MIN_W, MIN_H = 200, 150
EDGE_MARGIN = 24            # lebar zona sudut untuk resize

# --- eyes ---
STROKE = 12                # tebal garis pada ukuran dasar
EYE_RADIUS = 30
EYE_HALF_GAP = 65          # jarak tiap mata dari tengah
EYE_CY_RATIO = 0.42        # posisi vertikal mata (rasio tinggi window)
MIN_SCALE = 0.45

# --- moods (urutan = referensi aset mata) ---
MOODS = ["default", "senang", "ceria", "memelas", "jahil", "excited",
         "datar", "wink", "sedih", "marah", "mati"]
NO_BLINK = ("excited", "datar", "wink", "mati")

# --- LLM (bisa di-override lewat env) ---
OLLAMA_HOST = os.getenv("BANGBOO_OLLAMA_HOST", "http://localhost:11434")
OLLAMA_URL = OLLAMA_HOST + "/api/generate"
MODEL = os.getenv("BANGBOO_MODEL", "gemma2:2b")

# --- timings (ms) ---
BLINK_MIN, BLINK_MAX = 2800, 5000
THINK_MIN, THINK_MAX = 12000, 20000
POLL_MS = 200
BLINK_HOLD = 130

# --- needs / drive ---
NEED_TICK_MS = 8000        # seberapa sering kebutuhan naik
NEED_URGENT = 70           # ambang batas kebutuhan jadi mendesak
CLICK_MOVE_TOL = 6         # geser < px ini dianggap klik (elus), bukan drag
