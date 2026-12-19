#!/usr/bin/env python3
"""把 src/ 下的 CSS 和 JS 全部内联进 workspace.html，生成 dist/workspace.html。

后端的 CSP 只允许内联脚本和样式（script-src 'unsafe-inline'），所以界面必须是单文件。
源文件仍然分开放在 src/ 里便于维护，每次启动前由 serve.py 自动调用本脚本。
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"
CSS_ORDER = ["design-tokens.css", "components.css", "live.css"]
JS_ORDER = [
    "desktop-components.js", "layout-engine.js", "command-registry.js", "sidebar-model.js",
    "grid-model.js", "navigation-model.js", "inspector-model.js", "reader-model.js",
    "eva-api.js", "eva-model.js", "eva-store.js", "workspace.js",
]


def build():
    html = (SRC / "workspace.html").read_text(encoding="utf-8")
    css = "\n".join("/* %s */\n%s" % (n, (SRC / n).read_text(encoding="utf-8")) for n in CSS_ORDER)
    parts = []
    for name in JS_ORDER:
        text = (SRC / name).read_text(encoding="utf-8")
        if "</script" in text.lower():
            sys.exit("打包失败：%s 含有 </script" % name)
        parts.append("/* %s */\n%s\n" % (name, text))
    if "</style" in css.lower():
        sys.exit("打包失败：CSS 含有 </style")
    html = re.sub(r'<link rel="stylesheet" href="[^"]+">', "", html)
    html = re.sub(r"<script src=\"[^\"]+\"></script>", "", html)
    html = html.replace("</head>", '<link rel="icon" href="data:,">\n<style>\n%s\n</style></head>' % css, 1)
    html = html.replace("</body>", "<script>\n%s\n</script></body>" % "\n".join(parts), 1)
    # 启动时先显示登录层，脚本登录成功后再移除这个类
    html = html.replace("<body>", '<body class="logged-out">', 1)
    DIST.mkdir(exist_ok=True)
    (DIST / "workspace.html").write_text(html, encoding="utf-8")
    return len(html)


if __name__ == "__main__":
    size = build()
    print("已生成 %s（%d 字节）" % (DIST / "workspace.html", size))
