"""英文を読みやすい形に直し、Kokoro(無料の音声合成)で声にする。"""
import hashlib
import os
import re
import urllib.request

import numpy as np
from num2words import num2words

from . import config

SR = config.SAMPLE_RATE
_engine = None

# ---------------------------------------------------------------- 読み方を直す
_TITLES = [(r"\bMs\.", "Miz"), (r"\bMrs\.", "Missus"), (r"\bMr\.", "Mister"), (r"\bDr\.", "Doctor"),
           (r"\bInc\.", "Incorporated"), (r"\bCo\.", "Company"), (r"\bLtd\.", "Limited"),
           (r"\bNo\.\s*(?=\d)", "number "), (r"\bSt\.(?=\s|$)", "Street"), (r"\bAve\.", "Avenue"),
           (r"\betc\.", "et cetera"), (r"&", " and "), (r"%", " percent")]


def _words(n: int) -> str:
    return num2words(n).replace(",", "").replace("-", " ")


def _time(m: re.Match) -> str:
    h, mi, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if h > 12 or mi > 59:
        return m.group(0)
    body = _words(h)
    if mi:
        body += (" oh " if mi < 10 else " ") + _words(mi)
    elif not ap:
        body += " o'clock"
    if ap:
        body += " A M" if ap[0].lower() == "a" else " P M"
        if m.group(0).endswith(".") and m.end() == len(m.string):
            body += "."
    return body


def _money(m: re.Match) -> str:
    whole, cents = int(m.group(1).replace(",", "")), int(m.group(2) or 0)
    if m.group(3):
        return f"{_words(whole)} {m.group(3)} dollars"
    out = f"{_words(whole)} dollar{'' if whole == 1 else 's'}"
    return out + (f" and {_words(cents)} cent{'' if cents == 1 else 's'}" if cents else "")


def normalize(text: str) -> str:
    """数字・時刻・金額・略語を、読み間違えない書き方にする。"""
    t = text.replace("’", "'").replace("“", '"').replace("”", '"').replace("—", ", ").replace("–", " to ")
    for pat, rep in _TITLES:
        t = re.sub(pat, rep, t)
    t = re.sub(r"\$\s?([\d,]*\d)(?:\.(\d\d))?(?:\s+(hundred|thousand|million|billion))?", _money, t)
    t = re.sub(r"\b(\d{1,2}):(\d\d)(?:\s*([AaPp]\.?\s?[Mm]\b\.?))?", _time, t)
    t = re.sub(r"\b(\d{1,2})()\s*([AaPp]\.?[Mm]\b\.?)", _time, t)
    t = re.sub(r"\b\d{1,3}(?:,\d{3})+\b", lambda m: _words(int(m.group(0).replace(",", ""))), t)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------- 合成
def fetch_models() -> None:
    os.makedirs(config.MODEL_DIR, exist_ok=True)
    for name, sha in config.MODEL_FILES.items():
        path = os.path.join(config.MODEL_DIR, name)
        if not os.path.exists(path):
            print(f"[speech] downloading {name}")
            urllib.request.urlretrieve(config.MODEL_URL + name, path + ".part")
            os.replace(path + ".part", path)
        with open(path, "rb") as f:
            got = hashlib.file_digest(f, "sha256").hexdigest()
        if got != sha:
            os.remove(path)
            raise SystemExit(f"{name} の中身が想定と違います({got})")


def engine():
    global _engine
    if _engine is None:
        from kokoro_onnx import Kokoro
        fetch_models()
        model, voices = (os.path.join(config.MODEL_DIR, n) for n in config.MODEL_FILES)
        _engine = Kokoro(model, voices)
    return _engine


def silence(sec: float) -> np.ndarray:
    return np.zeros(int(SR * sec), dtype=np.float32)


def _level(a: np.ndarray, target_rms: float = 0.085) -> np.ndarray:
    """声ごとの音量の差をそろえる(音割れしない範囲で)。"""
    voiced = a[np.abs(a) > 0.01]
    if not len(voiced):
        return a
    a = a * (target_rms / max(float(np.sqrt(np.mean(voiced ** 2))), 1e-4))
    peak = float(np.abs(a).max())
    return a * (0.95 / peak) if peak > 0.95 else a


def _pieces(text: str, limit: int = 320) -> list[str]:
    """長い文章は文の切れ目で分ける(1回に合成できる長さに上限があるため)。"""
    out, buf = [], ""
    for s in re.split(r"(?<=[.!?])\s+", text):
        if buf and len(buf) + len(s) > limit:
            out.append(buf)
            buf = ""
        buf = f"{buf} {s}".strip()
    return out + ([buf] if buf else [])


def say(text: str, voice: str, wpm: float) -> np.ndarray:
    v = config.VOICES[voice]
    speed = min(1.35, max(0.7, wpm / v["wpm"]))
    parts = []
    for piece in _pieces(normalize(text)):
        a, sr = engine().create(piece, voice=v["id"], speed=speed, lang=v["lang"])
        if sr != SR or len(a) < SR * 0.15:
            raise RuntimeError(f"音声を作れませんでした: {piece[:80]}")
        parts += [_level(np.asarray(a, dtype=np.float32)), silence(0.3)]
    return np.concatenate(parts[:-1])
