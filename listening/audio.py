"""教材1回分を、問題パート+復習パートの MP3 にする。

  python -m listening.audio lessons/0001.json --out out
"""
import argparse
import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import lameenc
import numpy as np

from . import config, lesson as L
from .speech import SR, say, silence


class Track:
    def __init__(self, wpm: float):
        self.parts, self.wpm, self.marks = [], wpm, []

    @property
    def seconds(self) -> float:
        return sum(map(len, self.parts)) / SR

    def mark(self, name: str) -> None:
        self.marks.append({"at": round(self.seconds), "name": name})

    def pause(self, sec: float) -> None:
        self.parts.append(silence(sec))

    def tell(self, text: str, after: float = 0.6) -> None:
        self.parts += [say(text, config.NARRATOR, config.NARRATOR_WPM), silence(after)]

    def speak(self, voice: str, text: str, after: float = 0.45) -> float:
        a = say(text, voice, self.wpm)
        self.parts += [a, silence(after)]
        return len(a) / SR


def build(les: dict) -> Track:
    t = Track(config.LEVEL_WPM[les["level"]])
    qs = L.questions(les)
    by_part = {p: [q for q in qs if q["part"] == p] for p in (2, 3, 4)}

    t.mark("Part 2")
    t.pause(0.5)
    t.tell(f"Daily listening practice, number {les['no']}.", 1.0)
    t.tell("Part two. You will hear a question or statement, and three responses. "
           "Choose the best response, A, B, or C.", 1.5)
    for q in by_part[2]:
        ask, reply = q["voices"]
        t.tell(f"Number {q['no']}.", 0.5)
        t.speak(ask, q["q"], 0.9)
        for letter, c in zip("ABC", q["choices"]):
            t.speak(reply, f"{letter}.", 0.12)
            t.speak(reply, c, 0.55)
        t.pause(config.PAUSE_PART2 - 0.55)

    for part, key, lead in (
            (3, "part3", "Part three. You will hear some conversations. For each one, answer three questions "
                         "printed on your question page."),
            (4, "part4", "Part four. You will hear some talks given by one speaker. For each one, answer three "
                         "questions printed on your question page.")):
        t.mark(f"Part {part}")
        t.pause(1.0)
        t.tell(lead, 1.5)
        for i, b in enumerate(les[key]):
            block = [q for q in by_part[part] if q["set"] == i]
            first, last = block[0]["no"], block[-1]["no"]
            t.tell(f"Questions {first} through {last} refer to the following {b['intro']}.", 1.0)
            for v, text in b["lines"]:
                t.speak(v, text)
            t.pause(1.0)
            for q in block:
                t.tell(f"Number {q['no']}. {q['q']}",
                       config.PAUSE_GRAPHIC if q["type"] == "V" else config.PAUSE_PART34)

    # ---- 復習パート: 正解と根拠の文をもう一度聞き、直後の間でまねして言う
    t.mark("復習パート")
    t.pause(1.5)
    t.tell("Review. You will hear each answer and the key sentence again. Repeat it in the pause.", 1.2)
    for q in by_part[2]:
        ask, reply = q["voices"]
        t.tell(f"Number {q['no']}. {q['answer']}.", 0.3)
        t.speak(ask, q["q"], 0.5)
        sec = t.speak(reply, q["choices"]["ABC".index(q["answer"])], 0.0)
        t.pause(max(1.5, sec * config.PAUSE_REPEAT + 0.6))
    for part, key in ((3, "part3"), (4, "part4")):
        for q in by_part[part]:
            voice = next((v for v, text in les[key][q["set"]]["lines"]
                          if L._norm(q["key"]) in L._norm(text)), les[key][q["set"]]["lines"][0][0])
            t.tell(f"Number {q['no']}. {q['answer']}.", 0.3)
            sec = t.speak(voice, q["key"], 0.0)
            t.pause(max(1.5, sec * config.PAUSE_REPEAT + 0.6))
    t.tell("That is the end of today's practice.", 0.5)
    return t


def encode(pcm: np.ndarray, path: str) -> None:
    enc = lameenc.Encoder()
    enc.set_bit_rate(config.MP3_BITRATE_KBPS)
    enc.set_in_sample_rate(SR)
    enc.set_channels(1)
    enc.set_quality(2)
    data = (np.clip(pcm, -1, 1) * 32767).astype("<i2").tobytes()
    with open(path, "wb") as f:
        f.write(enc.encode(data) + enc.flush())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("lesson")
    ap.add_argument("--out", default="out")
    args = ap.parse_args()
    les = L.load(args.lesson)
    bad, _ = L.check(les)
    if bad:
        raise SystemExit("\n".join(bad))
    os.makedirs(args.out, exist_ok=True)
    t = build(les)
    tag = f"no-{les['no']:04d}"
    path = os.path.join(args.out, f"{tag}.mp3")
    encode(np.concatenate(t.parts), path)
    d = datetime.strptime(les["date"], "%Y-%m-%d")
    meta = {"tag": tag, "no": les["no"], "level": les["level"],
            "title": f"{d.month}/{d.day} 第{les['no']}回 {les['title']}", "summary": les["focus"],
            "published": datetime.now(ZoneInfo("Asia/Tokyo")).isoformat(timespec="seconds"),
            "duration": round(t.seconds), "size": os.path.getsize(path), "marks": t.marks}
    with open(os.path.join(args.out, f"{tag}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"[audio] {path} {t.seconds / 60:.1f}分 {meta['size'] / 1e6:.1f}MB {t.marks}")


if __name__ == "__main__":
    main()
