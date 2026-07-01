"""Bangboo speech — emoji stripping + bahasa bangboo (booify)."""
import re
import random

# suku kata bangboo
BOO_SYL = ["boo", "bo", "bu", "boop", "buu", "bop", "beep", "bii", "boh", "bwoo", "bup"]

EMOJI_RE = re.compile(
    "[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U0001F1E6-\U0001F1FF"
    "←-⇿⬀-⯿✅❌️]"
)


def strip_emoji(s):
    """Buang emoji + spasi berlebih."""
    return EMOJI_RE.sub("", s).strip()


def booify(text):
    """Ubah kalimat jadi bahasa bangboo, jumlah suku kata ~ jumlah kata.

    Tanda tanya / seru di akhir dipertahankan supaya intonasinya kebawa.
    """
    text = strip_emoji(text)
    words = [w for w in re.split(r"\s+", text) if w]
    n = max(2, min(6, len(words) or 2))
    end = "?" if text.endswith("?") else ("!" if text.endswith("!") else "")
    syl = " ".join(random.choice(BOO_SYL) for _ in range(n))
    return syl.capitalize() + end
