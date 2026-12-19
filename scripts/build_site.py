# -*- coding: utf-8 -*-
"""《润泽说 道可道之龙文鞭影》章页／读页装配器。

骨架：scripts/outline.py（三十章 · 四联一读 · 全卷一百四十四读）
底本：scripts/longwen_source.py（白文，五百三十对）
数据：scripts/data_*.py，暴露 LESSONS = [dict, ...]
产物：docs/readNNN.html（读页）、docs/chapNN.html（章页）、docs/index.html、
      docs/课次表.html、docs/fig/线谱-NNN.svg
"""
import os
import re
import glob
import importlib.util
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "scripts"))

from pinyin_tone_score import build as build_score  # noqa
from outline import CHAPTERS, TOTAL_READS, chapter, reading  # noqa
from longwen_source import YUN, total as total_pairs  # noqa
from pypinyin import lazy_pinyin, Style

BOOK = "润泽说 道可道之龙文鞭影"
CN = "〇一二三四五六七八九"


def cn_num(n, width=3):
    s = "".join(CN[int(c)] for c in str(n))
    return "〇" * (width - len(s)) + s


def load_lessons():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "data_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(m.LESSONS)
    out.sort(key=lambda d: d["no"])
    return out


# ---------------- 拼音 ----------------
def _plain(py):
    import unicodedata
    out = []
    for ch in py:
        if ch == "ü":
            out.append("v")
            continue
        out.append(unicodedata.normalize("NFD", ch)[0])
    return "".join(out)


PYFIX = {}  # (读号, 字) → (拼音, 调号)


def phrases_of(pairs, no=None):
    """四联八句 → 八行字格。"""
    rows = []
    for a, b in pairs:
        for s in (a, b):
            py = lazy_pinyin(s, style=Style.TONE3, neutral_tone_with_five=False)
            row = []
            for ch, p in zip(s, py):
                tone = 0
                m = re.search(r"([1-5])$", p)
                if m:
                    tone = int(m.group(1))
                    tone = 0 if tone == 5 else tone
                    p = p[:-1]
                fix = PYFIX.get((no, ch))
                if fix:
                    p, tone = _plain(fix[0]), fix[1]
                if ch == "〇" or not re.match(r"[\u4e00-\u9fff]", ch):
                    p, tone = "", 0
                row.append((ch, p, tone))
            for i, (ch, p, tone) in enumerate(row[:-1]):
                nxt = row[i + 1][2]
                if ch == "一" and tone == 1 and nxt == 4 and (no, ch) not in PYFIX:
                    row[i] = (ch, "yi", 2)
                elif ch == "不" and tone == 4 and nxt == 4 and (no, ch) not in PYFIX:
                    row[i] = (ch, "bu", 2)
            rows.append(row)
    return rows


HEAD = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="theme.css">
<style>
.dui{{text-align:center;margin:3px 0;line-height:2.2;letter-spacing:.12em;font-size:clamp(20px,4.6vw,25px)}}
.dui .p{{color:#8a2f22}}
.lead2{{font-size:13px;color:#6b6459;line-height:1.9;margin:0 0 .6em}}
table{{width:100%;border-collapse:collapse}}
th,td{{padding:8px 9px;vertical-align:top;text-align:left}}
thead th{{font-size:12.5px;color:#6b6459;font-weight:500;border-bottom:1px solid #e0d8c8}}
td.sj,td.xj{{font-size:17px;letter-spacing:.1em;white-space:nowrap}}
td.df{{font-size:13.5px;line-height:1.85;color:#4a4439}}
tr.zrow td{{background:#f7f5ef;border-bottom:1px solid #e6e0d2;padding:0}}
.zr{{font-size:13.5px;line-height:1.95;color:#4a4439;padding:9px 10px}}
.zk{{display:inline-block;margin-right:.5em;padding:.1em .45em;border:1px solid #d8cfbd;border-radius:2px;
    font-size:12px;color:#8a2f22;letter-spacing:.08em;vertical-align:.08em}}
.zc{{font-weight:600;color:#8a2f22}}
.zw{{color:#2b2620}}
.zz+.zz{{margin-top:.7em;padding-top:.7em;border-top:1px dotted #ddd6c7}}
.zj{{display:inline-block;margin-right:.45em;padding:0 .34em;border-radius:2px;background:#efe9db;
    font-size:11.5px;color:#6b6459;vertical-align:.1em}}
.zd{{display:block;margin-top:.25em;color:#4a4439}}
.zd::before{{content:"断语 · ";color:#8a2f22}}
details{{margin-top:.4em}}
summary{{cursor:pointer;color:#8a2f22;font-size:12.5px}}
.zfull{{margin:.4em 0 0;font-size:12.5px;line-height:1.9;color:#6b6459}}
</style>
</head>"""

TABS = """<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="print" onclick="window.print()">打印</button>
</div>"""

JS = """<script>
(function(){
  var b=document.body;
  document.querySelectorAll('.tabs button').forEach(function(btn){
    btn.addEventListener('click',function(){
      var v=btn.dataset.v; if(v==='print') return;
      b.className='v-'+v;
      document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on')});
      btn.classList.add('on');
      window.scrollTo({top:0,behavior:'smooth'});
    });
  });
})();
</script>"""


def read_page(d, svg, chap, rd):
    no = d["no"]
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in d.get("tags", []))
    poem = "".join(
        f'<div class="dui">{a}，<span class="p">。</span>{b}。</div>'.replace(
            '<span class="p">。</span>', '')
        for a, b in d["pairs"])
    poem = "".join(f'<div class="dui">{a}，{b}。</div>' for a, b in d["pairs"])

    what = "\n".join(f"  <p>{p}</p>" for p in d["kid"]["what"])
    steps = "\n".join(f'    <li><b>{a}</b>{b}</li>' for a, b in d["kid"]["steps"])
    zis = "\n".join(
        (f'    <div class="zibox"><div class="tian"><i class="th"></i><i class="tv"></i><span class="z">{z[0]}</span></div>'
         f'<span class="p">{z[1]}</span><span class="s">{z[2]}</span></div>'
         if len(z) == 3 else
         f'    <div class="zibox"><div class="tian"><i class="th"></i><i class="tv"></i><span class="z">{z[0]}</span></div></div>')
        for z in d["kid"]["zi"])
    why = "\n".join(f"  <p>{p}</p>" for p in d["par"]["why"])

    rows = []
    for i, (a, b) in enumerate(d["pairs"]):
        df = d["par"]["duifa"][i] if i < len(d["par"]["duifa"]) else ""
        rows.append(f'  <tr><td class="sj">{a}</td><td class="xj">{b}</td><td class="df">{df}</td></tr>')
        z = d["zhu"][i] if i < len(d["zhu"]) else None
        if z:
            cells = []
            for key, lbl, txt in (("a", "上", a), ("b", "下", b)):
                g = z[key]
                cells.append(
                    '<div class="zz">'
                    f'<span class="zj">{lbl}</span><span class="zc">{g["chu"]}</span>　'
                    f'<span class="zw">{g["wen"]}</span>'
                    f'<span class="zd">{g["duan"]}</span>'
                    f'<details><summary>{g.get("jt", "旧注（吕注 · 哀笺）")}</summary>'
                    f'<p class="zfull">{g["jiu"]}</p></details>'
                    '</div>')
            rows.append('  <tr class="zrow"><td colspan="3"><div class="zr">'
                        + "".join(cells) + '</div></td></tr>')
    struct = "\n".join(rows)

    yun = "\n".join(f"  <p>{p}</p>" for p in d["par"]["yun"])
    dian = "\n".join(f'    <div class="gloss"><b>{a}</b>　{b}</div>' for a, b in d["par"]["dian"])
    qs = "\n".join(f'  <li>{q}<span class="ans">要点：{a}</span></li>' for q, a in d["par"]["questions"])
    note = ""
    if d["par"].get("note"):
        note = f'  <h2>给家长的一句</h2>\n  <div class="gloss">{d["par"]["note"]}</div>'

    return f"""{HEAD.format(title=f'第{no:03d}读 {d["title"]} · 儿童版／家长版 · {BOOK}',
                        desc=f'{d["title"]}。四联八句，出典、断语与拆读。')}
<body class="v-kid"><div class="page">

<div class="top"><span>{BOOK}</span><span>{chap["vol"]} · {chap["title"]}</span></div>
<h1 style="font-size:min(29px,calc(320px / {max(len(d["title"]),6)}));letter-spacing:.14em">{d["title"]}</h1>
<div class="byline">第{cn_num(no)}读　｜　第{cn_num(chap["no"], 2)}章 {chap["title"]}　｜　第{cn_num(rd["du"], 2)}读　对 {rd["start"]}–{rd["end"]}</div>
<div class="tags">{tag_html}</div>

{TABS}

<div class="wrap2">

<!-- ================= 儿童版 ================= -->
<section class="v-kid kid">
  <div class="kk">儿 童 版 · {d["tpl"]}</div>
  <div class="poem">{poem}</div>
  <div class="scorebox">
{svg}
  </div>
  <h2>这四联在说什么</h2>
{what}
  <h2>现在做三件事</h2>
  <ul class="steps">
{steps}
  </ul>
  <h2>认三个字</h2>
  <div class="zirow">
{zis}
  </div>
</section>

<!-- ================= 家长版 ================= -->
<section class="v-parent par">
  <div class="pp">家 长 版 · 讲 义</div>
  <h2>为什么这四对为一读</h2>
{why}
  <h2>一联一联读</h2>
  <p class="lead2">四联八句，逐联读解；每联之下附注层三行——出典行（书名＋原文一句）、断语行（一句断此事此义，本库自撰者句末标「补」）、折叠行（出处摘录，供核对）。</p>
  <table>
    <thead><tr><th>上句</th><th>下句</th><th>读法</th></tr></thead>
    <tbody>
{struct}
    </tbody>
  </table>
  <h2>读法与用韵</h2>
{yun}
  <h2>三个词</h2>
{dian}
  <h2>四问与答案要点</h2>
  <ol>
{qs}
  </ol>
{note}
</section>

</div>

<footer><span>{BOOK} · 第{no:03d}读</span><span>四联一读 · 儿童版与家长版对读</span></footer>
</div>
{JS}
</body></html>
"""


def chap_page(c, done):
    rows = []
    for rd in c["reads"]:
        d = done.get(rd["no"])
        t = d["title"] if d else "待造"
        cls = "" if d else " style=\"color:#9a9082\""
        head = "，".join(f'{a}，{b}' for a, b in rd["pairs"])
        if d:
            rows.append(f'<tr><td><a href="read{rd["no"]:03d}.html">{rd["no"]:03d}</a></td>'
                        f'<td>{t}</td><td class="q">{head}</td></tr>')
        else:
            rows.append(f'<tr><td>{rd["no"]:03d}</td><td><span{cls}>待造</span></td>'
                        f'<td class="q">{head}</td></tr>')
    body = "\n".join(rows)
    n_done = sum(1 for rd in c["reads"] if rd["no"] in done)
    return f"""{HEAD.format(title=f'{c["title"]} · {BOOK}', desc=f'{c["title"]}，共 {len(c["reads"])} 读，{c["n_pairs"]} 对。')}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>{c["vol"]}</span></div>
<h1 style="font-size:min(28px,calc(320px / {max(len(c["title"]),5)}));letter-spacing:.12em">{c["title"]}</h1>
<div class="byline">第{cn_num(c["no"], 2)}章　｜　{c["n_pairs"]} 对　｜　{len(c["reads"])} 读　｜　已刊 {n_done} 读</div>
<table style="margin-top:18px">
<thead><tr><th style="width:64px">读</th><th style="width:150px">题</th><th>四联</th></tr></thead>
<tbody>
{body}
</tbody></table>
<p style="margin-top:22px"><a href="index.html">← 回全卷</a></p>
<footer><span>{BOOK}</span><span>{c["vol"]} · 第{cn_num(c["no"], 2)}章</span></footer>
</div></body></html>
"""


def index_page(done):
    rows = []
    for c in CHAPTERS:
        n_done = sum(1 for rd in c["reads"] if rd["no"] in done)
        first = c["reads"][0]["no"]
        rows.append(
            f'<tr><td class="n">{c["no"]:02d}</td>'
            f'<td><a href="chap{c["no"]:02d}.html">{c["title"]}</a></td>'
            f'<td class="m">{c["vol"]}</td><td class="m">{c["n_pairs"]} 对</td>'
            f'<td class="m">{len(c["reads"])} 读</td>'
            f'<td class="m">{"已刊 " + str(n_done) if n_done else "待造"}</td></tr>')
    body = "\n".join(rows)
    nd = len(done)
    return f"""{HEAD.format(title=BOOK + ' · 三十韵三十章', desc='三十韵为纲、四联一读：龙文鞭影通释，儿童版与家长版对读。')}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>体例 v1.0</span></div>
<h1 style="font-size:min(30px,calc(360px / 9));letter-spacing:.14em">龙文鞭影</h1>
<div class="byline">明·萧良有 纂辑　杨臣诤 增订　清·李恩绶 校补　｜　三十韵 · 三十章 · {TOTAL_READS}读 · {total_pairs()}对</div>
<p class="lead">一韵一章，章内四联为一读，一读一页、一读一谱。原文四言对句一句一典，注层三行：出典、断语、出处摘录；儿童版分人物型、名物型、语典型三路，家长版逐联拆读。</p>
<table style="margin-top:14px">
<thead><tr><th style="width:46px">章</th><th>章题</th><th style="width:88px">卷</th><th style="width:64px">对</th><th style="width:56px">读</th><th style="width:86px">进度</th></tr></thead>
<tbody>
{body}
</tbody></table>
<p style="margin-top:20px">全卷已刊 <b>{nd}</b> 读（共 {TOTAL_READS} 读）。</p>
<footer><span>{BOOK}</span><span>三十韵三十章 · 四联一读</span></footer>
</div></body></html>
"""


def plan_page(done):
    rows = []
    for c in CHAPTERS:
        for rd in c["reads"]:
            d = done.get(rd["no"])
            mark = "已刊" if d else "待造"
            head = "，".join(f'{a}，{b}' for a, b in rd["pairs"])
            link = f'<a href="read{rd["no"]:03d}.html">{rd["no"]:03d}</a>' if d else f'{rd["no"]:03d}'
            rows.append(f'<tr><td class="n">{link}</td><td class="m">{c["no"]:02d}</td>'
                        f'<td class="m">{c["title"]}</td><td class="m">{rd["start"]}–{rd["end"]}</td>'
                        f'<td class="m">{mark}</td><td class="q">{head}</td></tr>')
    body = "\n".join(rows)
    return f"""{HEAD.format(title='课次表 · ' + BOOK, desc='三十章、一百四十四读的对次与进度总表。')}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>课次表</span></div>
<h1 style="font-size:min(26px,calc(320px / 7));letter-spacing:.12em">课次表</h1>
<div class="byline">三十章 · {TOTAL_READS}读 · {total_pairs()}对 · {total_pairs()*2}句</div>
<table style="margin-top:14px">
<thead><tr><th style="width:52px">读</th><th style="width:40px">章</th><th style="width:150px">章题</th><th style="width:64px">对次</th><th style="width:52px">进度</th><th>四联</th></tr></thead>
<tbody>
{body}
</tbody></table>
<footer><span>{BOOK}</span><span><a href="index.html">← 回全卷</a></span></footer>
</div></body></html>
"""


def build_read(d):
    c, rd = reading(d["no"])
    phrases = phrases_of(d["pairs"], d["no"])
    svgpath = os.path.join(DOCS, "fig", f'线谱-{d["no"]:03d}.svg')
    build_score(f'{d["title"]}', f'{d["no"]:03d}', phrases, svgpath, embed=True)
    s = open(svgpath, encoding="utf-8").read()
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", s).replace("<svg ", '<svg class="tonefig" ', 1)
    open(os.path.join(DOCS, f'read{d["no"]:03d}.html'), "w", encoding="utf-8").write(read_page(d, s, c, rd))
    return svgpath


def main():
    lessons = load_lessons()
    done = {d["no"]: d for d in lessons}
    for d in lessons:
        c, rd = reading(d["no"])
        # 底本核对：对句必须与底本逐字相同
        src = c and YUN[c["no"] - 1]["pairs"][rd["start"] - 1:rd["end"]]
        if [tuple(p) for p in d["pairs"]] != [tuple(p) for p in src]:
            print(f'  ! 第{d["no"]:03d}读 对句与底本不合')
        for i, (a, b) in enumerate(d["pairs"]):
            z = d["zhu"][i]
            for k in ("a", "b"):
                g = z[k]
                assert g.get("chu") and g.get("wen") and g.get("duan") and g.get("jiu"), (d["no"], i, k)
        build_read(d)
    for c in CHAPTERS:
        open(os.path.join(DOCS, f'chap{c["no"]:02d}.html'), "w", encoding="utf-8").write(chap_page(c, done))
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(index_page(done))
    plan_html = plan_page(done)
    open(os.path.join(DOCS, "课次表.html"), "w", encoding="utf-8").write(plan_html)
    # 同一页另出 ASCII 文件名一份：部分服务端与 curl 不转义中文路径会回 400
    open(os.path.join(DOCS, "kecibiao.html"), "w", encoding="utf-8").write(plan_html)
    print(f'装配完成：{len(lessons)} 读 / {len(CHAPTERS)} 章 / {TOTAL_READS} 读骨架')


if __name__ == "__main__":
    main()
