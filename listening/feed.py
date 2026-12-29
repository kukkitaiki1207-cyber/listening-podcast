"""回の一覧(data/episodes.json)から、RSSフィード・問題ページ・表紙を site/ に書き出す。

  python -m listening.feed --add out/no-0001.json --site site
"""
import argparse
import glob
import json
import os
from datetime import datetime
from email.utils import format_datetime
from xml.sax.saxutils import escape

from . import config, lesson as L, page

DB = os.path.join("data", "episodes.json")


def site_url() -> str:
    owner, name = os.getenv("GITHUB_REPOSITORY", "your-name/listening-podcast").split("/", 1)
    return (os.getenv("SITE_URL") or f"https://{owner.lower()}.github.io/{name}").rstrip("/") + "/"


def make_cover(path: str) -> None:
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (1400, 1400), (31, 122, 85))
    d = ImageDraw.Draw(img)
    d.text((110, 150), "LISTENING", font=ImageFont.load_default(size=190), fill="white")
    d.text((96, 400), "50", font=ImageFont.load_default(size=620), fill="white")
    d.rectangle([0, 1130, 1400, 1400], fill=(230, 241, 236))
    d.text((110, 1205), "every morning", font=ImageFont.load_default(size=100), fill=(31, 122, 85))
    img.save(path, "PNG")


def build_rss(episodes: list[dict], site: str) -> str:
    items = []
    for ep in episodes:
        link = f"{site}e/{ep['no']:04d}/"
        starts = " / ".join(f"{m['at'] // 60}:{m['at'] % 60:02d} {m['name']}" for m in ep["marks"])
        desc = (f"<p>{escape(ep['summary'])}</p><p>問題ページ(設問・マーク欄・採点・解説): <a href=\"{link}\">{link}</a></p>"
                f"<p>{escape(starts)}</p>")
        items.append(f"""    <item>
      <title>{escape(ep['title'])}</title>
      <link>{link}</link>
      <description><![CDATA[{desc}]]></description>
      <enclosure url="{site}audio/{ep['tag']}.mp3" length="{ep['size']}" type="audio/mpeg"/>
      <guid isPermaLink="false">{ep['tag']}</guid>
      <pubDate>{format_datetime(datetime.fromisoformat(ep['published']))}</pubDate>
      <itunes:duration>{ep['duration']}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
    </item>""")
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(config.SHOW_TITLE)}</title>
    <link>{site}</link>
    <atom:link href="{site}feed.xml" rel="self" type="application/rss+xml"/>
    <description>{escape(config.SHOW_DESCRIPTION)}</description>
    <language>{config.SHOW_LANGUAGE}</language>
    <itunes:author>{escape(config.SHOW_AUTHOR)}</itunes:author>
    <itunes:image href="{site}cover.png"/>
    <itunes:category text="Education"><itunes:category text="Language Learning"/></itunes:category>
    <itunes:explicit>false</itunes:explicit>
    <itunes:block>Yes</itunes:block>
{chr(10).join(items)}
  </channel>
</rss>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--add", nargs="*", default=[], help="追加する回の情報(out/no-XXXX.json)")
    ap.add_argument("--site", default="site")
    args = ap.parse_args()

    with open(DB, encoding="utf-8") as f:
        episodes = {e["tag"]: e for e in json.load(f)}
    for path in args.add:
        new = L.load(path)
        episodes[new["tag"]] = new
    ordered = sorted(episodes.values(), key=lambda e: -e["no"])
    for i, e in enumerate(ordered):
        e["has_audio"] = i < config.KEEP_EPISODES
    with open(DB, "w", encoding="utf-8") as f:
        json.dump(ordered, f, ensure_ascii=False, indent=2)

    site, live = site_url(), [e for e in ordered if e["has_audio"]]
    lessons = [x for x in map(L.load, sorted(glob.glob("lessons/*.json"))) if f"no-{x['no']:04d}" in episodes]
    os.makedirs(args.site, exist_ok=True)
    for x in lessons:
        folder = os.path.join(args.site, "e", f"{x['no']:04d}")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "index.html"), "w", encoding="utf-8") as f:
            f.write(page.lesson_page(x, episodes[f"no-{x['no']:04d}"]))
    with open(os.path.join(args.site, "index.html"), "w", encoding="utf-8") as f:
        f.write(page.index_page(lessons, site))
    with open(os.path.join(args.site, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(build_rss(live, site))
    make_cover(os.path.join(args.site, "cover.png"))
    print(f"[feed] 音声{len(live)}回・問題ページ{len(lessons)}回 -> {site}feed.xml")


if __name__ == "__main__":
    main()
