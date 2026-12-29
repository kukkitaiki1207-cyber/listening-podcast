"""問題ページ(設問・選択肢・マーク欄・採点・スクリプトと解説)を作る。"""
from html import escape as h

from . import config, lesson as L

CSS = """
:root{--ink:#1d2521;--sub:#5c6862;--line:#d5ded9;--bg:#f6f8f7;--card:#fff;--main:#1f7a55;--main-soft:#e6f1ec;
--bad:#b3471a;--bad-soft:#fbeee7;--on:#fff}
@media(prefers-color-scheme:dark){:root{--ink:#e6ebe8;--sub:#a0ada6;--line:#35413b;--bg:#141816;--card:#1c211e;
--main:#5fc198;--main-soft:#1f3a2f;--bad:#f0956a;--bad-soft:#3d251a;--on:#10201a}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Hiragino Sans","Noto Sans JP","Yu Gothic UI",sans-serif;
padding-bottom:88px}
main{max-width:720px;margin:0 auto;padding:20px 16px}
h1{font-size:1.35rem;line-height:1.4;margin:.1em 0 .3em}h2{font-size:1.1rem;margin:2.2em 0 .2em}
h2+p{margin:.1em 0 1em}p{margin:.5em 0}.sub{color:var(--sub);font-size:.88rem}
a{color:var(--main)}
audio{width:100%;margin:12px 0 8px}.jump{display:flex;flex-wrap:wrap;gap:8px}
button{font:inherit;color:inherit;background:var(--card);border:1px solid var(--line);border-radius:8px;min-height:44px;
padding:6px 14px;cursor:pointer}
button:focus-visible,label:focus-within{outline:3px solid var(--main);outline-offset:2px}
.primary{background:var(--main);border-color:var(--main);color:var(--on);font-weight:700}
.p2{border-top:1px solid var(--line);padding:8px 0}
.row{display:flex;align-items:center;gap:10px}.no{font-weight:700;min-width:2.2em;font-variant-numeric:tabular-nums}
.opts{display:flex;gap:8px;flex:1}.opts label{flex:1;max-width:96px;text-align:center}
label{display:block;border:1px solid var(--line);border-radius:8px;background:var(--card);padding:9px 12px;cursor:pointer}
input[type=radio]{position:absolute;opacity:0;pointer-events:none}
label:has(input:checked){background:var(--main-soft);border-color:var(--main);font-weight:700}
.set{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin:16px 0}
.set h3{font-size:1rem;margin:0 0 .4em}.q{margin:18px 0 0}.q>p{font-weight:700;margin:0 0 8px}
.q label{margin:6px 0;background:transparent}
table{border-collapse:collapse;width:100%;margin:10px 0;font-size:.95rem}caption{font-weight:700;text-align:left;padding:4px 0}
td,th{border:1px solid var(--line);padding:7px 10px;text-align:left}th{background:var(--main-soft)}
.ans{display:none;margin:10px 0 4px;padding:10px 14px;border-radius:8px;background:var(--main-soft);font-size:.94rem}
.ans p{margin:.35em 0}.en{font-family:Georgia,"Times New Roman",serif;font-size:1.02rem}
.graded .ans{display:block}.graded .miss>.ans{background:var(--bad-soft)}
.judge{font-weight:700}.graded .miss .judge{color:var(--bad)}.graded .hit .judge{color:var(--main)}
.graded label.right{border-color:var(--main);box-shadow:inset 0 0 0 1px var(--main)}
.graded .miss label:has(input:checked):not(.right){background:var(--bad-soft);border-color:var(--bad)}
.graded label{pointer-events:none}
#result{display:none}.graded #result{display:block}
.score{display:flex;flex-wrap:wrap;gap:6px 26px;margin:8px 0}.score b{font-size:1.5rem;font-variant-numeric:tabular-nums}
#code{font:600 1rem/1.9 ui-monospace,Menlo,Consolas,monospace;word-spacing:.3em;background:var(--main-soft);border-radius:8px;
padding:8px 12px;overflow-wrap:anywhere;user-select:all}
.bar{position:fixed;inset:auto 0 0;background:var(--card);border-top:1px solid var(--line);
padding:10px 16px calc(10px + env(safe-area-inset-bottom))}
.bar>div{max-width:720px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:12px}
.graded .ungraded{display:none}body:not(.graded) .aftergrade{display:none}
"""

JS = """
const KEY=document.body.dataset.key, ID='listening-'+document.body.dataset.no, $=s=>document.querySelector(s);
const store={get(){try{return JSON.parse(localStorage.getItem(ID))||{}}catch(e){return{}}},
set(v){try{localStorage.setItem(ID,JSON.stringify(v))}catch(e){}}};
const pick=n=>{const c=$('input[name=q'+n+']:checked');return c?c.value:'-'};
const answers=()=>[...KEY].map((_,i)=>pick(i+1)).join('');
const parts=JSON.parse(document.body.dataset.parts);
function count(){const n=answers().replace(/-/g,'').length;$('#count').textContent='回答 '+n+' / '+KEY.length;return n}
function save(graded){store.set({a:answers(),g:graded})}
function grade(jump){const a=answers();let html='';
[['全体',1,KEY.length],...parts].forEach(([name,from,to])=>{let ok=0;for(let i=from;i<=to;i++)if(a[i-1]===KEY[i-1])ok++;
const all=to-from+1;html+='<div><span class="sub">'+name+'</span><br><b>'+Math.round(ok/all*100)+'%</b> <span class="sub">'+ok+' / '+all+'問</span></div>'});
$('.score').innerHTML=html;$('#code').textContent=a.match(/.{1,5}/g).join(' ');
document.querySelectorAll('[data-q]').forEach(el=>{const i=el.dataset.q-1,ok=a[i]===KEY[i];
el.classList.toggle('hit',ok);el.classList.toggle('miss',!ok);
el.querySelector('.judge').textContent=(ok?'正解 ':a[i]==='-'?'未回答。正解は ':'不正解。正解は ')+KEY[i]});
document.body.classList.add('graded');save(true);if(jump)$('#result').scrollIntoView({behavior:'smooth'})}
document.addEventListener('change',e=>{if(e.target.type==='radio'){count();save(false)}});
$('#grade').onclick=()=>{const left=KEY.length-count();if(left&&!confirm('まだ'+left+'問が未回答です。採点しますか。'))return;grade(true)};
$('#again').onclick=()=>{if(!confirm('回答を消して、最初から解き直しますか。'))return;store.set({});location.hash='';location.reload()};
$('#copy').onclick=async()=>{const t=$('#code').textContent;try{await navigator.clipboard.writeText(t);$('#copy').textContent='コピーしました'}
catch(e){getSelection().selectAllChildren($('#code'));$('#copy').textContent='選択しました。長押しでコピー'}};
const au=$('audio');document.querySelectorAll('[data-at]').forEach(b=>b.onclick=()=>{au.currentTime=+b.dataset.at;au.play()});
const s=store.get();if(s.a)[...s.a].forEach((c,i)=>{const r=$('input[name=q'+(i+1)+'][value="'+c+'"]');if(r)r.checked=true});
count();if(s.g)grade(false);
"""


def _radio(no: int, letter: str, text: str = "", right: bool = False) -> str:
    cls = ' class="right"' if right else ""
    body = f"{letter}. {h(text)}" if text else letter
    aria = "" if text else f' aria-label="{no}番 {letter}"'
    return f'<label{cls}><input type="radio" name="q{no}" value="{letter}"{aria}>{body}</label>'


def _part2(q: dict) -> str:
    opts = "".join(_radio(q["no"], c, right=c == q["answer"]) for c in "ABC")
    script = "".join(f'<p class="en">{"ABC"[i]}. {h(c)}</p>' for i, c in enumerate(q["choices"]))
    return f"""<div class="p2" data-q="{q['no']}"><div class="row"><span class="no">{q['no']}</span>
<div class="opts" role="radiogroup" aria-label="{q['no']}番">{opts}</div></div>
<div class="ans"><p><span class="judge"></span> <span class="sub">{config.TYPES[q['type']]}</span></p>
<p class="en">{h(q['q'])}</p>{script}<p>{h(q['ja'])}</p><p>{h(q['why'])}</p></div></div>"""


def _names(lines: list) -> dict:
    """声の名前を、スクリプトに表示する Woman / Man に置きかえる。"""
    out, seen = {}, {"w": 0, "m": 0}
    people = list(dict.fromkeys(v for v, _ in lines))
    for v in people:
        sex = v.split("_")[1][0]
        seen[sex] += 1
        many = sum(p.split("_")[1][0] == sex for p in people) > 1
        out[v] = ("Woman" if sex == "w" else "Man") + (f" {seen[sex]}" if many else "")
    return out


def _block(b: dict, qs: list[dict], part: int) -> str:
    g = ""
    if b.get("graphic"):
        head, *rows = b["graphic"]["rows"]
        g = (f'<table><caption>{h(b["graphic"]["title"])}</caption><tr>' + "".join(f"<th>{h(c)}</th>" for c in head) + "</tr>"
             + "".join("<tr>" + "".join(f"<td>{h(c)}</td>" for c in r) + "</tr>" for r in rows) + "</table>")
    body = ""
    for q in qs:
        opts = "".join(_radio(q["no"], "ABCD"[i], c, "ABCD"[i] == q["answer"]) for i, c in enumerate(q["choices"]))
        body += f"""<div class="q" data-q="{q['no']}"><p>{q['no']}. {h(q['q'])}</p>
<div role="radiogroup" aria-label="{q['no']}番">{opts}</div>
<div class="ans"><p><span class="judge"></span> <span class="sub">{config.TYPES[q['type']]}</span></p>
<p>{h(q['ja'])}</p><p class="en">{h(q['key'])}</p><p>{h(q['why'])}</p></div></div>"""
    names = _names(b["lines"])
    script = "".join(f'<p class="en">{"" if part == 4 else f"<b>{names[v]}:</b> "}{h(t)}</p>' for v, t in b["lines"])
    return f"""<section class="set"><h3>{qs[0]['no']}〜{qs[-1]['no']} <span class="sub">{h(b['intro'])}</span></h3>{g}{body}
<div class="ans"><p><b>スクリプト</b></p>{script}<p><b>日本語訳</b></p><p>{h(b['ja'])}</p></div></section>"""


def _head(title: str) -> str:
    return (f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            f'initial-scale=1"><meta name="robots" content="noindex"><title>{h(title)}</title><style>{CSS}</style></head>')


def lesson_page(les: dict, ep: dict | None) -> str:
    qs = L.questions(les)
    p2, p34 = config.PART2_COUNT, config.PART2_COUNT + config.PART3_SETS * 3
    parts = f'[["Part 2",1,{p2}],["Part 3",{p2 + 1},{p34}],["Part 4",{p34 + 1},{config.TOTAL}]]'
    if ep and ep.get("has_audio", True):
        player = (f'<audio controls preload="none" src="../../audio/{ep["tag"]}.mp3"></audio><div class="jump">'
                  + "".join(f'<button data-at="{m["at"]}">{h(m["name"])}へ</button>' for m in ep["marks"]) + "</div>")
    else:
        player = '<audio hidden></audio><p class="sub">この回の音声は配信を終了しました。</p>'
    blocks = {k: "".join(_block(b, [q for q in qs if q["part"] == p and q["set"] == i], p) for i, b in enumerate(les[k]))
              for k, p in (("part3", 3), ("part4", 4))}
    phrases = "".join(f'<tr><td class="en">{h(x["en"])}</td><td>{h(x["ja"])}</td></tr>' for x in les["phrases"])
    return f"""{_head(f"第{les['no']}回 {les['title']}")}
<body data-no="{les['no']}" data-key="{L.key_string(les)}" data-parts='{parts}'><main>
<p class="sub">{h(config.SHOW_TITLE)} 第{les['no']}回 {les['date'].replace('-', '/')} レベル{les['level']}</p>
<h1>{h(les['title'])}</h1><p>{h(les['focus'])}</p>{player}
<section id="result"><h2>採点結果</h2><div class="score"></div>
<p>下の文字列を、英語学習ログの「リスニング記録」シートの黄色いセルに貼ると記録されます。</p>
<p id="code"></p><button id="copy" class="primary">回答をコピー</button></section>
<h2>Part 2 応答問題</h2><p class="sub">質問と3つの応答は音声だけです。聞こえた記号を選んでください。</p>
{"".join(_part2(q) for q in qs if q["part"] == 2)}
<h2>Part 3 会話問題</h2><p class="sub">会話が始まる前に、設問を先に読んでおきます。</p>{blocks['part3']}
<h2>Part 4 説明文問題</h2><p class="sub">1人の話を聞いて3問に答えます。</p>{blocks['part4']}
<section class="aftergrade"><h2>今日の表現</h2><table>{phrases}</table></section>
<p class="sub">問題はAIが作ったオリジナル、音声は合成音声(Kokoro)です。TOEICはETSの登録商標で、このページはETSとは関係ありません。
<a href="../../">ほかの回を見る</a></p></main>
<div class="bar"><div><span id="count"></span><button id="grade" class="primary ungraded">採点する</button>
<button id="again" class="aftergrade">解き直す</button></div></div>
<script>{JS}</script></body></html>
"""


def index_page(lessons: list[dict], site: str) -> str:
    rows = "".join(f'<p class="p2"><a href="e/{x["no"]:04d}/">第{x["no"]}回 {h(x["title"])}</a><br>'
                   f'<span class="sub">{x["date"].replace("-", "/")} レベル{x["level"]}</span></p>'
                   for x in sorted(lessons, key=lambda x: -x["no"]))
    return f"""{_head(config.SHOW_TITLE)}<body><main><h1>{h(config.SHOW_TITLE)}</h1>
<p>ポッドキャストアプリに次のURLを登録すると、新しい回が毎日届きます。</p>
<p id="code">{site}feed.xml</p><h2>問題ページ</h2>{rows or '<p class="sub">最初の回を準備しています。</p>'}
<p class="sub">{h(config.SHOW_DESCRIPTION)}</p></main></body></html>
"""
