# 润泽说 道可道之龙文鞭影

蒙学读本。明·萧良有纂辑《蒙养故事》，杨臣诤增订改名，清·李恩绶校补，来集之音注。

- 在线阅读：https://q1z2q3-debug.github.io/daokedao-longwenbianying/
- 课次表：https://q1z2q3-debug.github.io/daokedao-longwenbianying/kecibiao.html

## 体例（C 案：韵章为纲 · 四联一读）

- **一韵一章**，三十韵三十章；章题作「韵名 · 四字立意」，如「一东 · 开篇立极」。
- **章内四联一读**：一读一页、一读一谱；末读不足四联者以余对收篇，不跨韵。
- 全书 530 对、1060 句，切为 144 读。
- 一读四层：原文（拼音声调线谱）／注层三行（出典·原文一句、断语、旧注折叠）／儿童版（人物型·名物型·语典型三模板）／家长版（逐联读解、韵部平仄、三个词、四问）。
- 细目见 `SPEC.md`。

## 目录

- `scripts/longwen_source.py`　底本白文（三十韵、五百三十对，唯一底本）
- `scripts/outline.py`　全卷骨架（三十章、一百四十四读）
- `scripts/data_*.py`　读页内容源
- `scripts/build_site.py`　装配器，出 `docs/`
- `docs/`　Pages 站点（main 分支 /docs）
- `scripts/存疑台账.md`　待核条目，不隐不删

## 构建

```
python3 scripts/build_site.py
```

## 范围

正编三十韵全收。清·李晖吉、徐瓒《龙文鞭影》二集**不入本库**，别裁另册。

## 底本与许可

底本：通行本《龙文鞭影》（萧良有纂辑、杨臣诤增订、李恩绶校补系统），据中华典藏影录本录入，参校查字典语文网全文。旧注取吕注、哀笺原貌，删冗不改意。正文 CC BY-NC-SA 4.0，`scripts/` 走 MIT。
