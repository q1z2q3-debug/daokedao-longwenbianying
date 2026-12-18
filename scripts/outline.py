# -*- coding: utf-8 -*-
"""《润泽说 道可道之龙文鞭影》全卷骨架：三十韵三十章，章内四联一读。

C 案骨架（2026-12-19 定）：**韵章为纲·四联一读**。
  - 一韵一章，共三十章；章题＝韵名＋四字立意（如「一东 · 开篇立极」）。
  - 章内每四联（八句）为一「读」，一读一页、一读一谱。
  - 一韵末读不足四联者，就以余对收篇，不跨韵借对。
  - 读号三位补零，连续编号 001 起；章号两位补零。

底本对句见 longwen_source.py。全卷 530 对、1060 句。
"""

from longwen_source import YUN

# 章题：一韵一题，四字立意。题由本库自拟，随文定，不作底本之文。
TITLES = {
    1: "开篇立极",
    2: "帝业相承",
    3: "隐显殊途",
    4: "才德相形",
    5: "出处两端",
    6: "书剑分途",
    7: "智愚对镜",
    8: "王霸迭兴",
    9: "门第清华",
    10: "荣枯一瞬",
    11: "贞邪并列",
    12: "经术传家",
    13: "恩仇往复",
    14: "寒士风骨",
    15: "宦海升沉",
    16: "仙凡异境",
    17: "清逸出尘",
    18: "奇癖成趣",
    19: "豪气凌云",
    20: "放达任真",
    21: "妍丑并陈",
    22: "帝王气象",
    23: "刚肠烈胆",
    24: "幽人素业",
    25: "禅悟玄机",
    26: "名士风流",
    27: "清操自守",
    28: "博识多闻",
    29: "隐逸高蹈",
    30: "收卷归趣",
}

PER_READ = 4  # 四联一读


def build():
    out = []
    no = 0
    for y in YUN:
        pairs = y["pairs"]
        reads = []
        for i in range(0, len(pairs), PER_READ):
            no += 1
            chunk = pairs[i:i + PER_READ]
            reads.append(dict(no=no, du=len(reads) + 1, start=i + 1,
                              end=i + len(chunk), n=len(chunk), pairs=chunk))
        out.append(dict(no=y["no"], yun=y["name"], vol=y["vol"],
                        title=f'{y["name"]} · {TITLES[y["no"]]}',
                        n_pairs=len(pairs), reads=reads))
    return out


CHAPTERS = build()
TOTAL_READS = sum(len(c["reads"]) for c in CHAPTERS)


def chapter(no):
    for c in CHAPTERS:
        if c["no"] == no:
            return c
    raise KeyError(no)


def reading(no):
    """按读号取（章, 读）。"""
    for c in CHAPTERS:
        for r in c["reads"]:
            if r["no"] == no:
                return c, r
    raise KeyError(no)


if __name__ == "__main__":
    print(f"章 {len(CHAPTERS)}　读 {TOTAL_READS}　对 {sum(c['n_pairs'] for c in CHAPTERS)}")
    for c in CHAPTERS:
        print(f'{c["no"]:02d} {c["title"]:<12} 对{c["n_pairs"]:>3}　读{len(c["reads"])}')
