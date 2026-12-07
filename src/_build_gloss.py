# -*- coding: utf-8 -*-
"""构建 _gloss.json：为方名/本草名/穴位名/症状指针/书名生成四语言释义。
来源分层：人工词典 > 本草典官方英文 > 机械组合 > 拼音兜底。"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from zhconv import convert
from pypinyin import lazy_pinyin, Style

BASE = Path(__file__).parent
from _gloss_manual import FORM, SYM, HERB3, BOOK

SUF = {"汤": ("Decoction", "Decocción", "Abkochung", "Décoction"),
       "丸": ("Pill", "Píldora", "Pille", "Pilule"),
       "散": ("Powder", "Polvo", "Pulver", "Poudre"),
       "膏": ("Paste", "Pasta", "Paste", "Pâte"),
       "丹": ("Elixir", "Elixir", "Elixier", "Élixir"),
       "饮": ("Decoction", "Decocción", "Abkochung", "Décoction"),
       "煎": ("Decoction", "Decocción", "Abkochung", "Décoction")}


def py(name):
    return " ".join(lazy_pinyin(convert(name, "zh-hans"), Style.TONE)).capitalize()


def collect():
    d = BASE
    html = (d / "双引擎辨证原型_v4.html").read_text(encoding="utf-8")
    F_ALL = json.loads(re.search(r"const F_ALL = (\[.*?\]);\n", html, re.S).group(1))
    OFF = json.loads((d / "app_data_v4/official_all.json").read_text(encoding="utf-8"))
    ben = json.loads((d / "app_data_v4/bencaodian.json").read_text(encoding="utf-8"))
    SIX = json.loads(re.search(r"const SIX = (\{.*?\});\n", html).group(1))
    books = json.loads((d / "app_data_v4/ancient_books_index.json").read_text(encoding="utf-8"))
    names = list(dict.fromkeys([f["name"] for f in F_ALL] + [o["name"] for o in OFF]))
    herbs = [h["name_zh"] for h in ben["herbs"]]
    acu = [a["name_zh"] for a in ben["acupoints"]]
    ben_en = {h["name_zh"]: h["name_en"] for h in ben["herbs"]}
    ben_f = {f["name_zh"]: f["name_en"] for f in ben["formulas"]}
    ben_a = {a["name_zh"]: a["name_en"] for a in ben["acupoints"]}
    merid = {m["name_zh"]: m["name_en"] for m in ben["meridians"]}
    syms = list(dict.fromkeys(SIX["extSymptoms"].values()))
    bnames = [b["name"] for b in books if b.get("name")]
    return names, herbs, acu, syms, bnames, ben_en, ben_f, ben_a, merid, ben


def compose(name, ben_en, ben_a):
    """机械组合：方名 -> 药味列表 + 剂型，返回 (en, es, de, fr) 或 None。"""
    n = convert(name, "zh-hans")
    m = re.match(r"^(.+?)(汤|丸|散|膏|丹|饮|煎)$", n)
    if not m:
        return None
    core, suf = m.group(1), m.group(2)
    parts = re.split(r"(?:加|合)", core)
    herbs_en, herbs_l = [], []
    ok_en = ok_l = True
    for i, p in enumerate(parts):
        p = p.strip()
        if not p:
            continue
        cand = None
        if p in ben_en or p in ben_a:
            cand = p
        else:
            p2 = re.sub(r"^(大小|小|大|炙|生|干|鲜|白|赤|炒|去|熬|醋|酒)", "", p)
            if p2 in ben_en or p2 in ben_a:
                cand = p2
            else:
                # 药名包含匹配：在 seg 里找已知药（如 桂枝加厚朴杏仁汤 -> 厚朴+杏仁）
                hits = [h for h in sorted(ben_en, key=len, reverse=True) if len(h) >= 2 and h in p]
                hits2 = [h for h in sorted(HERB3, key=len, reverse=True) if len(h) >= 2 and h in p]
                hits = list(dict.fromkeys(hits + hits2))
                if hits:
                    cand = hits
        if cand is None:
            ok_en = ok_l = False
            break
        if isinstance(cand, list):
            for h in cand:
                e = ben_en.get(h) or {"桂枝": "Cinnamon Twig"}.get(h)
                if e is None:
                    ok_en = False
                l = HERB3.get(h)
                if l is None:
                    ok_l = False
                herbs_en.append((h, e))
                herbs_l.append((h, l))
        else:
            e = ben_en.get(cand) or ben_a.get(cand)
            if e is None:
                ok_en = False
            l = HERB3.get(cand)
            if l is None:
                ok_l = False
            herbs_en.append((cand, e))
            herbs_l.append((cand, l))
    if not herbs_en:
        return None
    sfx = SUF.get(suf)
    out = []
    for li, ok in ((0, ok_en), (1, ok_l), (2, ok_l), (3, ok_l)):
        if not ok:
            out.append(None)
            continue
        if li == 0:
            names = [e for _, e in herbs_en]
        else:
            hi = li - 1  # HERB3 元组为 (es, de, fr)
            names = [(l[hi] if l else None) for _, l in herbs_l]
            if any(x is None for x in names):
                out.append(None)
                continue
        join = ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1]
        out.append(f"{join} {sfx[li]}")
    return tuple(out)


def main():
    names, herbs, acu, syms, bnames, ben_en, ben_f, ben_a, merid, ben = collect()
    gloss = {}

    def put(zh, en=None, es=None, de=None, fr=None, pyname=None):
        zh = zh.strip()
        if not zh:
            return
        e = {"py": pyname or py(zh), "en": en, "es": es, "de": de, "fr": fr}
        if zh in gloss:
            old = gloss[zh]
            for k in ("en", "es", "de", "fr"):
                if old[k] is None:
                    old[k] = e[k]
            return
        gloss[zh] = e

    # 1. 手写方名
    for zh, v in FORM.items():
        put(zh, *v)
    # 2. 症状指针（人工）
    for zh, v in SYM.items():
        put(zh, *v)
    # 3. 书目（人工优先）
    for zh, v in BOOK.items():
        put(zh, *v)
    # 4. 本草典官方英文：药、方、穴、经
    for zh, en in ben_en.items():
        l = HERB3.get(zh)
        es, de, fr = (l if l else (None, None, None))
        put(zh, en, es, de, fr)
    for zh, en in ben_f.items():
        put(zh, en)
    for zh, en in ben_a.items():
        put(zh, en, en, en, en)
    for zh, en in merid.items():
        put(zh, en)
    # 5. 全部方名：人工没有的用机械组合
    n_comp = 0
    for n in names:
        key = convert(n, "zh-hans").strip()
        if key not in gloss:
            r = compose(n, ben_en, ben_a)
            if r:
                put(key, *r)
                n_comp += 1
            else:
                put(key)
        else:
            # 补缺
            r = compose(n, ben_en, ben_a)
            if r:
                g = gloss[key]
                for i, k in enumerate(("en", "es", "de", "fr")):
                    if g[k] is None and r[i]:
                        g[k] = r[i]
    # 6. 症状指针兜底（人工没覆盖到的）
    for s in syms:
        if s not in gloss:
            put(s)
    # 7. 书名兜底
    for b in bnames:
        key = convert(b, "zh-hans").strip()
        if key not in gloss:
            put(key)
    # 8. 药味兜底（组成里的药可能在 ben_en 之外）
    html = (BASE / "双引擎辨证原型_v4.html").read_text(encoding="utf-8")
    F_ALL = json.loads(re.search(r"const F_ALL = (\[.*?\]);\n", html, re.S).group(1))
    for f in F_ALL:
        for c in f.get("components", []):
            h = c["name"]
            if h and h not in gloss:
                put(h)
    # 8b. HERB3 中 Bencaodian 未收录的药也登记（en 用 ben_en 或空）
    for h, l in HERB3.items():
        if h not in gloss:
            put(h, ben_en.get(h), l[0], l[1], l[2])
    # 9. 繁体别名：把简体 key 的释义复制到繁体写法
    extra = {}
    for zh, g in list(gloss.items()):
        t = convert(zh, "zh-hant")
        if t != zh:
            extra[t] = g
    gloss.update(extra)

    out = BASE / "_gloss.json"
    out.write_text(json.dumps(gloss, ensure_ascii=False).replace("</", "<\\/"), encoding="utf-8")
    cov = {k: sum(1 for v in gloss.values() if v[k]) for k in ("en", "es", "de", "fr")}
    print("total keys:", len(gloss), "coverage:", cov, "composed:", n_comp)


if __name__ == "__main__":
    main()
