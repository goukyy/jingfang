# -*- coding: utf-8 -*-
"""从安卓App的 formula_rules.dart 抽取六经问诊规则为 JSON。"""
import re, ast, json, os
from pathlib import Path

BASE = str(Path(__file__).resolve().parent.parent)  # 仓库根目录
src = os.path.join(BASE, '05_参考安卓App_完整/lib/engine/formula_rules.dart')
s = open(src, encoding='utf-8').read()
consts = dict(re.findall(r"const String (kQ\d+) = '([^']+)';", s))


def lit_map(text):
    """解析 Dart 的 {k: [1,2]} / {k: 'v'} 常量 map 为 Python 对象。"""
    t = re.sub(r'//[^\n]*', '', text)
    for k, v in consts.items():
        t = re.sub(r'(?<![\w])' + k + r'(?=\s*:)', repr(v), t)
    t = re.sub(r'([{,]\s*)([A-Za-z_]\w*)(\s*:)', r"\1'\2'\3", t)
    t = re.sub(r',(\s*[}\]])', r'\1', t)
    return ast.literal_eval(t)


def grab_brace(text, start):
    """从 start 起按 { } 配对抽块（含字符串/注释感知）。"""
    d = 0; out = []; instr = None; esc = False; lc = False; bc = False
    i = start; n = len(text)
    while i < n:
        ch = text[i]; nxt = text[i + 1] if i + 1 < n else ''
        if lc:
            if ch == '\n': lc = False
            i += 1; continue
        if bc:
            if ch == '*' and nxt == '/': bc = False; i += 2; continue
            i += 1; continue
        if instr:
            out.append(ch)
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == instr: instr = None
            i += 1; continue
        if ch == '/' and nxt == '/': lc = True; i += 2; continue
        if ch == '/' and nxt == '*': bc = True; i += 2; continue
        if ch in "'\"": instr = ch; out.append(ch); i += 1; continue
        if ch == '{': d += 1; out.append(ch)
        elif ch == '}':
            d -= 1; out.append(ch)
            if d == 0: break
        else: out.append(ch)
        i += 1
    return ''.join(out)


# 顶层 Map
def top_map(marker):
    return lit_map(grab_brace(s, s.index(marker) + len(marker)))


qopts = top_map('const Map<String, List<String>> qOptions =')
exts = top_map('const Map<String, String> extSymptoms =')
chains = top_map('const Map<String, List<String>> differentialChains =')

# 规则块：行级扫描
lines = s.split('\n')
blocks = []; cur = None; depth = 0
for ln in lines:
    if cur is None and re.match(r'\s*FormulaRule\(\s*$', ln):
        cur = [ln]; depth = ln.count('(') - ln.count(')'); continue
    if cur is not None:
        cur.append(ln); depth += ln.count('(') - ln.count(')')
        if depth <= 0:
            blocks.append('\n'.join(cur)); cur = None

rules = []
for b in blocks:
    nm = re.search(r"name:\s*'([^']+)'", b)
    if not nm:
        continue
    mer = re.search(r"meridian:\s*'([^']+)'", b)
    r = {'name': nm.group(1), 'meridian': mer.group(1) if mer else ''}
    for f in ('required', 'reference'):
        fm = re.search(f + r':\s*\{', b)
        r[f] = lit_map(grab_brace(b, fm.end() - 1)) if fm else {}
    for f in ('extRequired', 'extReference'):
        fm = re.search(f + r':\s*\{', b)
        if fm:
            blk = grab_brace(b, fm.end() - 1)
            blk = re.sub(r'//[^\n]*', '', blk)
            r[f] = re.findall(r"'([^']+)'", blk)
        else:
            r[f] = []
    dm = re.search(r"differential:\s*'((?:[^'\\]|\\.)*)'", b)
    r['differential'] = dm.group(1) if dm else ''
    rules.append(r)

out = {'qOptions': qopts, 'extSymptoms': exts,
       'differentialChains': chains, 'rules': rules}
dst = os.path.join(BASE, '03_app规划/_sixjing_rules.json')
with open(dst, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

from collections import Counter
print('写入:', dst)
print('规则:', len(rules), '十二问:', len(qopts), '扩展症状:', len(exts), '鉴别链:', len(chains))
print('六经分布:', dict(Counter(r['meridian'] for r in rules)))
print('样例:', json.dumps(rules[0], ensure_ascii=False)[:300] if rules else 'NONE')
