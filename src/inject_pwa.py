# -*- coding: utf-8 -*-
"""幂等注入 PWA 支持到 index.html，生成应用图标，并按内容哈希刷新 sw.js 版本号。

用法：python src/inject_pwa.py
重复运行不会重复插入标签；只要缓存资源内容变化，版本号自动变化。
"""
import hashlib
import json
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "index.html"
ICON_DIR = ROOT / "icons"

FONT_PATH = Path("C:/Windows/Fonts/msyhbd.ttc")
if not FONT_PATH.exists():
    FONT_PATH = Path("C:/Windows/Fonts/simhei.ttf")


def make_icon(size, maskable=False):
    """玉色底 + 白字「经方 / 辩症」+ 金色分隔线。maskable 版内容缩到安全区。"""
    scale = 0.72 if maskable else 1.0
    img = Image.new("RGB", (size, size), "#3f6b63")
    d = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(str(FONT_PATH), int(size * 0.28 * scale))
    f_small = ImageFont.truetype(str(FONT_PATH), int(size * 0.15 * scale))

    def center(text, font, y):
        box = d.textbbox((0, 0), text, font=font)
        width = box[2] - box[0]
        d.text(((size - width) / 2, y), text, font=font, fill="#ffffff")

    y_top = size * (1 - 0.49 * scale) / 2
    center("经方", f_big, y_top)
    center("辩症", f_small, y_top + size * 0.34 * scale)
    y_line = int(y_top + size * 0.52 * scale)
    d.line(
        [(size * 0.33, y_line), (size * 0.67, y_line)],
        fill="#d9b86a",
        width=max(2, int(size * 0.012)),
    )
    return img


ICON_DIR.mkdir(exist_ok=True)
for name, size, maskable in [
    ("icon-192.png", 192, False),
    ("icon-512.png", 512, False),
    ("icon-maskable-512.png", 512, True),
]:
    make_icon(size, maskable).save(ICON_DIR / name, optimize=True)
print("icons:", [p.name for p in sorted(ICON_DIR.glob("*.png"))])

s = HTML.read_text(encoding="utf-8")

# 运行时 title 会被 JS 改掉，但 PWA 安装取静态 title，这里一并修正
s = re.sub(
    r"<title>.*?</title>",
    "<title>经方辩症 · 双引擎辨证</title>",
    s,
    count=1,
    flags=re.S,
)

META = """<meta name="theme-color" content="#3f6b63">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="经方辩症">
<meta name="description" content="多语言离线中医辨证学习原型，仅供学习研究，不构成医疗建议。">
<link rel="manifest" href="./manifest.json">
<link rel="icon" type="image/png" href="./icons/icon-192.png">
<link rel="apple-touch-icon" href="./icons/icon-192.png">"""
if 'name="theme-color"' not in s:
    assert "</head>" in s, "</head> not found"
    s = s.replace("</head>", META + "\n</head>", 1)

REGISTRATION = """<script id="pwa-registration">
(function () {
  if (!('serviceWorker' in navigator)) return;
  if (location.protocol !== 'https:' && location.protocol !== 'http:') return;
  window.addEventListener('load', function () {
    navigator.serviceWorker.register('./sw.js', { scope: './' }).catch(function () {});
  });
  var sel = document.getElementById('lang');
  if (sel) sel.addEventListener('change', function () {
    var m = { zh: 'zh-CN', en: 'en', es: 'es', de: 'de', fr: 'fr' };
    document.documentElement.setAttribute('lang', m[sel.value] || 'zh-CN');
  });
})();
</script>"""
if 'id="pwa-registration"' not in s:
    assert "</body>" in s, "</body> not found"
    s = s.replace("</body>", REGISTRATION + "\n</body>", 1)

HTML.write_text(s, encoding="utf-8")
print("index.html injected:", HTML.stat().st_size, "bytes")
print("title:", re.search(r"<title>(.*?)</title>", s).group(1))


# ---------- 版本号 = 缓存资源内容指纹 ----------
# 不把 version.json 自身纳入哈希，避免自引用；它只是哈希的派生清单。
CACHE_ASSETS = [
    "index.html",
    "manifest.json",
    "icons/icon-192.png",
    "icons/icon-512.png",
    "icons/icon-maskable-512.png",
]


def build_content_version():
    digest = hashlib.sha256()
    entries = []
    for rel in CACHE_ASSETS:
        path = ROOT / rel
        if not path.exists():
            raise SystemExit("missing cache asset: " + rel)
        data = path.read_bytes()
        digest.update(rel.encode("utf-8"))
        digest.update(data)
        entries.append({
            "path": "./" + rel,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()[:16],
        })

    ver = digest.hexdigest()[:12]
    cache = "jingfang-" + ver

    (ROOT / "version.json").write_text(
        json.dumps({"cache": cache, "contentHash": ver, "assets": entries},
                   ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    sw_path = ROOT / "sw.js"
    sw = sw_path.read_text(encoding="utf-8")
    sw, n = re.subn(
        r"const CACHE = '[^']*';",
        "const CACHE = '" + cache + "';",
        sw,
        count=1,
    )
    if n != 1:
        raise SystemExit("sw.js: CACHE declaration not found")
    sw_path.write_text(sw, encoding="utf-8")

    print("cache version:", cache)
    print("version.json:", (ROOT / "version.json").stat().st_size, "bytes")


build_content_version()
