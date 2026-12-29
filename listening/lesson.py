"""教材ファイル(lessons/NNNN.json)を読み、50問がそろっているか検査する。

  python -m listening.lesson lessons/0001.json     検査して、記録シートに書く値を表示する
  python -m listening.lesson --plan                次の回の番号と、偏りのない正解の並びを提案する
"""
import collections
import glob
import json
import os
import random
import re
import sys

from . import config

LETTERS = "ABCD"


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def questions(lesson: dict) -> list[dict]:
    """50問を出題順に並べる。各問に no(番号)と part を付ける。"""
    out = []
    for item in lesson["part2"]:
        out.append({**item, "part": 2})
    for part, key in ((3, "part3"), (4, "part4")):
        for i, block in enumerate(lesson[key]):
            for q in block["questions"]:
                out.append({**q, "part": part, "set": i})
    for n, q in enumerate(out, 1):
        q["no"] = n
    return out


def key_string(lesson: dict) -> str:
    return "".join(q["answer"] for q in questions(lesson))


def type_string(lesson: dict) -> str:
    return "".join(q["type"] for q in questions(lesson))


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def check(lesson: dict, earlier: list[dict] = ()) -> tuple[list[str], list[str]]:
    """(直さないと公開できない問題, 気をつけたい点) を返す。"""
    bad, warn = [], []

    def need(cond, msg):
        if not cond:
            bad.append(msg)

    for k in ("no", "date", "level", "title", "focus", "part2", "part3", "part4", "phrases"):
        need(k in lesson, f"'{k}' がありません")
    if bad:
        return bad, warn
    need(lesson["level"] in config.LEVEL_WPM, "level は 1〜6")
    need(re.fullmatch(r"\d{4}-\d{2}-\d{2}", lesson["date"]), "date は YYYY-MM-DD")
    need(len(lesson["part2"]) == config.PART2_COUNT, f"Part 2 は{config.PART2_COUNT}問(今{len(lesson['part2'])}問)")
    need(len(lesson["part3"]) == config.PART3_SETS, f"Part 3 は{config.PART3_SETS}本(今{len(lesson['part3'])}本)")
    need(len(lesson["part4"]) == config.PART4_SETS, f"Part 4 は{config.PART4_SETS}本(今{len(lesson['part4'])}本)")

    for i, q in enumerate(lesson["part2"], 1):
        w = f"Part 2 の{i}問目"
        need(all(q.get(k) for k in ("q", "choices", "answer", "type", "ja", "why")), f"{w}: 項目が足りません")
        need(len(q.get("choices", [])) == 3, f"{w}: 選択肢は3つ")
        need(q.get("answer") in ("A", "B", "C"), f"{w}: answer は A〜C")
        need(q.get("type") in config.TYPES_PART2, f"{w}: type は {''.join(config.TYPES_PART2)}")
        v = q.get("voices", [])
        need(len(v) == 2 and all(x in config.VOICES for x in v), f"{w}: voices は声の名前2つ")

    for key, part in (("part3", 3), ("part4", 4)):
        for i, b in enumerate(lesson[key], 1):
            w = f"Part {part} の{i}本目"
            need(b.get("intro") and b.get("ja"), f"{w}: intro と ja が必要")
            lines = b.get("lines", [])
            need(lines and all(len(x) == 2 and x[0] in config.VOICES and x[1].strip() for x in lines),
                 f"{w}: lines は [声の名前, 英文] の並び")
            if bad:
                continue
            words = sum(len(x[1].split()) for x in lines)
            if not 75 <= words <= 175:
                warn.append(f"{w}: {words}語(目安は85〜150語)")
            people = {x[0] for x in lines}
            need(len(people) == 1 if part == 4 else len(people) in (2, 3), f"{w}: 話す人の数が合いません")
            texts = [_norm(x[1]) for x in lines]
            need(len(b.get("questions", [])) == 3, f"{w}: 設問は3つ")
            for j, q in enumerate(b.get("questions", []), 1):
                ww = f"{w} 設問{j}"
                need(all(q.get(k) for k in ("q", "choices", "answer", "type", "ja", "key", "why")),
                     f"{ww}: 項目が足りません")
                need(len(q.get("choices", [])) == 4 and len(set(map(_norm, q["choices"]))) == 4,
                     f"{ww}: 選択肢は重複なしで4つ")
                need(q.get("answer") in tuple(LETTERS), f"{ww}: answer は A〜D")
                need(q.get("type") in config.TYPES_PART34, f"{ww}: type は {''.join(config.TYPES_PART34)}")
                need(any(_norm(q.get("key", "")) in x for x in texts),
                     f"{ww}: key が、1人の発言の中の英文と一致しません: {q.get('key')}")
                if q.get("type") == "V":
                    need(b.get("graphic"), f"{ww}: 図表の問題なのに graphic がありません")
            if b.get("graphic"):
                g = b["graphic"]
                need(g.get("title") and g.get("rows") and len({len(r) for r in g["rows"]}) == 1,
                     f"{w}: graphic は title と、列数のそろった rows")
                need(any(q["type"] == "V" for q in b["questions"]), f"{w}: graphic を使う設問がありません")
    if bad:
        return bad, warn

    qs = questions(lesson)
    need(len(qs) == config.TOTAL, f"全部で{config.TOTAL}問(今{len(qs)}問)")
    for name, part_qs, letters in (("Part 2", [q for q in qs if q["part"] == 2], "ABC"),
                                   ("Part 3・4", [q for q in qs if q["part"] != 2], LETTERS)):
        c = collections.Counter(q["answer"] for q in part_qs)
        low, high = len(part_qs) / len(letters) * 0.6, len(part_qs) / len(letters) * 1.45
        need(all(low <= c[x] <= high for x in letters), f"{name}: 正解の記号が偏っています {dict(c)}")
        run = re.search(r"(.)\1{3,}", "".join(q["answer"] for q in part_qs))
        need(not run, f"{name}: 同じ記号の正解が4問以上続いています")
    longest = sum(len(q["choices"]["ABCD".index(q["answer"])]) == max(map(len, q["choices"]))
                  for q in qs if q["part"] != 2)
    if longest > 18:
        warn.append(f"Part 3・4: 正解がいちばん長い選択肢になっている問題が{longest}/36問あります")

    seen = {_norm(q["q"]) for e in earlier for q in e["part2"]}
    dup = [q["q"] for q in lesson["part2"] if _norm(q["q"]) in seen]
    need(not dup, f"過去の回と同じ Part 2 の質問: {dup}")
    return bad, warn


def _spread(n: int, letters: str) -> str:
    """記号の数がほぼ同じで、同じ記号が3つ以上続かない並びを作る。"""
    while True:
        extra = random.sample(letters, n % len(letters))
        s = list(letters * (n // len(letters))) + extra
        random.shuffle(s)
        if not re.search(r"(.)\1\1", "".join(s)):
            return "".join(s)


def plan() -> None:
    done = [load(p) for p in sorted(glob.glob("lessons/*.json"))]
    print(f"次の回の番号: {max((x['no'] for x in done), default=0) + 1}")
    print(f"Part 2 の正解: {' '.join(_spread(config.PART2_COUNT, 'ABC'))}")
    p34 = _spread(config.TOTAL - config.PART2_COUNT, LETTERS)
    sets = [p34[i:i + 3] for i in range(0, len(p34), 3)]
    print(f"Part 3 の正解: {' '.join(sets[:config.PART3_SETS])}")
    print(f"Part 4 の正解: {' '.join(sets[config.PART3_SETS:])}")
    for x in done[-14:]:
        scenes = " / ".join(b["lines"][0][1][:60] for k in ("part3", "part4") for b in x[k])
        print(f"第{x['no']}回 {x['title']}: {scenes}")


def main() -> None:
    if sys.argv[1:] == ["--plan"]:
        return plan()
    path = sys.argv[1]
    lesson = load(path)
    earlier = [load(p) for p in sorted(glob.glob("lessons/*.json")) if os.path.abspath(p) != os.path.abspath(path)]
    bad, warn = check(lesson, earlier)
    for m in warn:
        print(f"注意: {m}")
    if bad:
        print("\n".join(f"要修正: {m}" for m in bad))
        raise SystemExit(1)
    print(f"検査OK: 第{lesson['no']}回 {lesson['title']}")
    print(f"正解: {key_string(lesson)}")
    print(f"タイプ: {type_string(lesson)}")


if __name__ == "__main__":
    main()
