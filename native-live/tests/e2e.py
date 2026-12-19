"""EVA native-live 端到端验证：用真实 Chrome 走一遍登录、浏览、新建、编辑、标签、收藏、搜索、废纸篓、导入 PDF、标注。
每一步打印 PASS/FAIL，并截图到 /tmp/eva_eval/ 供人工核对。
注意：后端 CSP 禁止 eval，所以所有等待条件都写成函数（lambda），不用字符串表达式。"""
import sys
import time
from playwright.sync_api import sync_playwright

import os
BASE = os.environ.get("EVA_BASE", "http://127.0.0.1:8891")
OUT = os.environ.get("EVA_SHOTS", "/tmp/eva-e2e")
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond), detail))
    print(("PASS  " if cond else "FAIL  ") + name + ("  | " + detail if detail else ""))


def rows_has(name):
    return "n => [...document.querySelectorAll('#rows tr')].some(tr => tr.innerText.includes(n))"


def status_has(text):
    return "() => document.querySelector('#status').textContent.includes(%s)" % __import__("json").dumps(text)


def ensure_pdf():
    """生成一份 2 页的测试 PDF（已存在则跳过）。"""
    path = os.path.join(OUT, "test.pdf")
    if os.path.exists(path):
        return
    from PIL import Image, ImageDraw
    pages = []
    for i, color in enumerate([(235, 242, 250), (250, 242, 235)]):
        im = Image.new("RGB", (1240, 1754), color)
        d = ImageDraw.Draw(im)
        d.rectangle([80, 80, 1160, 1674], outline=(60, 90, 130), width=6)
        for k in range(14):
            d.line([140, 260 + k * 90, 1100, 260 + k * 90], fill=(120, 140, 170), width=3)
        pages.append(im)
    pages[0].save(path, save_all=True, append_images=pages[1:])


os.makedirs(OUT, exist_ok=True)
ensure_pdf()

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_context(bypass_csp=True, viewport={"width": 1440, "height": 900}).new_page()
    errors = []
    page.on("console", lambda m: errors.append("console." + m.type + ": " + m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))
    shot = lambda n: page.screenshot(path="%s/%s.png" % (OUT, n))

    # 1. 登录页
    page.goto(BASE + "/")
    page.wait_for_selector("#loginView", state="visible")
    check("登录页显示", page.is_visible("#loginForm"))
    shot("01-login")
    page.fill("#loginUser", "owner")
    page.fill("#loginPass", "wrong-password-1")
    page.click("#loginSubmit")
    page.wait_for_function("() => document.querySelector('#loginError').textContent.length > 0")
    check("错误密码被拒绝并提示", page.inner_text("#loginError") == "用户名或密码错误", page.inner_text("#loginError"))

    # 2. 正确登录
    page.fill("#loginPass", "EVApassword12345")
    page.click("#loginSubmit")
    page.wait_for_selector("#tree .tree-row", timeout=15000)
    page.wait_for_timeout(1800)
    check("登录后进入工作台", "logged-out" not in page.evaluate("document.body.className"))
    shot("02-workspace")
    side = page.inner_text("#tree")
    check("侧栏显示真实分组", "收件箱" in side and "项目资料" in side and "打开的资料库" in side, side.replace("\n", " | ")[:110])
    check("登录层已隐藏", not page.is_visible("#loginView"))

    # 3. 选中第一篇文档并阅读
    page.click("#rows tr")
    page.wait_for_timeout(1200)
    body = page.inner_text("#paper")
    check("阅读区显示真实正文", len(body) > 10, body[:60].replace("\n", " "))
    check("检查器显示文档信息", page.is_visible("#insContent .property-grid"))
    shot("03-reading")

    # 4. 新建笔记
    note = "验证笔记 %d" % int(time.time())
    page.click("#newDoc")
    page.wait_for_selector("#editor[open]")
    page.fill("#editName", note)
    page.fill("#editBody", "这是端到端验证新建的笔记。\n\n第二段：验证搜索。")
    page.click("#editorForm button[type=submit]")
    # 位于资料库根节点时会先询问放入哪个分组
    try:
        page.wait_for_selector("#askDialog[open]", timeout=2500)
        check("新建时询问放入哪个分组", page.is_visible("#askSelect"))
        page.click("#askForm button[type=submit]")
    except Exception:
        pass
    page.wait_for_function(rows_has(note), arg=note, timeout=15000)
    check("新建笔记后列表出现该文档", True)
    page.wait_for_timeout(1500)
    page.click("#rows tr:has-text('%s')" % note)
    page.wait_for_timeout(1200)
    check("新笔记正文可读", "验证搜索" in page.inner_text("#paper"), page.inner_text("#paper")[:60].replace("\n", " "))

    # 5. 行内编辑并保存
    page.click("#readerMode")
    page.wait_for_selector("#inlineEditor", state="visible")
    page.fill("#inlineBody", "这是端到端验证新建的笔记。\n\n第二段：验证搜索。\n\n第三段：行内编辑追加的内容。")
    page.click("#inlineSave")
    page.wait_for_function(status_has("已保存"), timeout=10000)
    check("行内编辑保存成功", "行内编辑追加" in page.inner_text("#paper"), page.inner_text("#status"))

    # 6. 标签
    tag = "验证标签"
    page.fill("#addTag", tag)
    page.press("#addTag", "Enter")
    page.wait_for_function("t => document.querySelector('#tags').innerText.includes(t)", arg=tag, timeout=8000)
    check("添加标签", tag in page.inner_text("#tags"))

    # 7. 收藏
    page.click("#favorite")
    page.wait_for_function("() => document.querySelector('#favorite').getAttribute('aria-pressed') === 'true'", timeout=8000)
    page.click("[data-group='favorites']")
    page.wait_for_timeout(800)
    check("收藏生效并出现在收藏视图", note in page.inner_text("#rows"), page.inner_text("#itemsCount"))
    shot("04-favorites")

    # 8. 搜索
    page.fill("#search", "行内编辑追加")
    page.wait_for_function(rows_has(note), arg=note, timeout=10000)
    page.wait_for_timeout(600)
    check("全文搜索命中正文内容", "搜索" in page.inner_text("#breadcrumbs"), page.inner_text("#status") + " / " + page.inner_text("#breadcrumbs").replace("\n", " "))
    shot("05-search")
    page.fill("#search", "")
    page.wait_for_timeout(600)

    # 9. 废纸篓与恢复
    page.click("#tree [data-group^='grp:'] >> nth=0")
    page.wait_for_timeout(800)
    page.click("#rows tr:has-text('%s')" % note)
    page.wait_for_timeout(500)
    page.click("#actions")
    page.click("#menu button:has-text('移至废纸篓 / 恢复')")
    page.wait_for_function(status_has("已移至废纸篓"), timeout=10000)
    page.click("[data-group='trash']")
    page.wait_for_timeout(800)
    check("移至废纸篓后出现在废纸篓视图", note in page.inner_text("#rows"))
    shot("06-trash")
    page.click("#rows tr:has-text('%s')" % note)
    page.wait_for_timeout(400)
    page.click("#actions")
    page.click("#menu button:has-text('移至废纸篓 / 恢复')")
    page.wait_for_selector("#askDialog[open]")
    page.click("#askForm button[type=submit]")
    page.wait_for_function(status_has("已恢复"), timeout=10000)
    check("从废纸篓恢复", True, page.inner_text("#status"))

    # 10. 导入 PDF 并阅读
    page.click("#tree [data-group^='grp:'] >> nth=0")
    page.wait_for_timeout(500)
    page.set_input_files("#fileInput", OUT + "/test.pdf")
    pdf = "test.pdf"
    page.wait_for_function(rows_has(pdf), arg=pdf, timeout=20000)
    page.wait_for_timeout(2500)
    page.click("#rows tr:has-text('%s')" % pdf)
    page.wait_for_function("() => { const i=document.querySelector('#pdfPages .pdf-sheet img'); return !!(i && i.naturalWidth>0); }", timeout=20000)
    n = page.evaluate("document.querySelectorAll('#pdfPages .pdf-sheet').length")
    check("PDF 页面渲染", n >= 2, "页面数 %d" % n)
    check("大小列已读出", "KB" in page.inner_text("#rows tr:has-text('%s')" % pdf), page.inner_text("#rows tr:has-text('%s')" % pdf).replace("\n", " | "))

    # 11. 标注：在第 1 页拖出一个矩形
    box = page.locator("#pdfPages .pdf-sheet").first.bounding_box()
    page.mouse.move(box["x"] + box["width"] * 0.2, box["y"] + box["height"] * 0.2)
    page.mouse.down()
    page.mouse.move(box["x"] + box["width"] * 0.6, box["y"] + box["height"] * 0.35, steps=8)
    page.mouse.up()
    page.wait_for_function(status_has("已添加标注"), timeout=10000)
    page.click("#showNotes")
    page.wait_for_timeout(800)
    check("PDF 拖拽添加标注并列入面板", "第 1 页" in page.inner_text("#insContent"), page.inner_text("#insContent")[:80].replace("\n", " "))
    shot("07-pdf-annot")

    # 12. 相关文档
    page.click("#inspect-network")
    page.wait_for_timeout(1500)
    shot("08-network")

    # 13. 深色主题与网格视图
    page.click("#theme")
    page.wait_for_timeout(400)
    shot("09-dark")
    page.click("#theme")
    page.click("#viewGrid")
    page.wait_for_timeout(500)
    check("网格视图切换", page.is_visible("#cards"))
    shot("10-grid")

    # 14. 退出登录
    page.click("button.linklike")
    page.wait_for_selector("#loginView", state="visible")
    check("退出登录回到登录页", True)

    # 输错密码那次测试必然产生一条 401 网络日志，属于预期；只统计脚本异常和其它错误
    real = [e for e in errors if "Failed to load resource: the server responded with a status of 401" not in e]
    check("浏览器无脚本异常（输错密码的 401 属预期）", len(real) == 0, "\n  ".join(real[:8]))
    browser.close()

fails = [r for r in results if not r[1]]
print("\n合计 %d 项，通过 %d，失败 %d" % (len(results), len(results) - len(fails), len(fails)))
sys.exit(1 if fails else 0)
