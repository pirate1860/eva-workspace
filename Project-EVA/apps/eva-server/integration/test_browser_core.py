"""Opt-in real Chromium smoke test; separate from ordinary unittest discovery."""
import tempfile,threading,socket,time
from pathlib import Path
import uvicorn
from playwright.sync_api import sync_playwright,expect
from server import initialize,build
from test_pdf_engine import fixture
def main():
    with tempfile.TemporaryDirectory() as td:
        initialize(td,"owner","synthetic-password-123")
        app=build(td)
        sock=socket.socket();sock.bind(("127.0.0.1",0));port=sock.getsockname()[1]
        server=uvicorn.Server(uvicorn.Config(app,log_level="error",lifespan="on"))
        worker=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True);worker.start()
        try:
            for _ in range(100):
                if server.started:break
                time.sleep(.05)
            assert server.started
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path="/usr/bin/chromium",headless=True,args=["--no-sandbox"])
                page=browser.new_page(viewport={"width":1440,"height":900});page.set_default_timeout(10000)
                errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(f"http://127.0.0.1:{port}/")
                page.locator("#username").fill("owner");page.locator("#password").fill("synthetic-password-123");page.locator("#login").locator("button.primary").click()
                expect(page.locator("#identity")).to_have_text("owner")
                page.locator("#nav button").filter(has_text="项目资料").click()
                expect(page.locator("#reader")).to_contain_text("欢迎使用 EVA")
                def submit():page.locator("#form button.primary").click()
                page.locator("#new").click();page.locator("#name").fill("Browser Core.md");page.locator("#content").fill("数据库检索 PostgreSQL 知识管理");submit()
                expect(page.locator("#reader")).to_contain_text("Browser Core.md")
                page.locator("#indexText").click();expect(page.locator("#message")).to_contain_text("READY")
                page.locator("#search").click();page.locator("#searchQuery").fill("body:数据库检索");submit();expect(page.locator("#list")).to_contain_text("Browser Core.md")
                page.locator("#refresh").click();expect(page.locator("#list")).to_contain_text("搜索结果")
                page.locator("#newSmart").click();page.locator("#smartName").fill("Core Dynamic");page.locator("#smartQuery").fill("tag:整理");submit()
                expect(page.locator("#list")).to_contain_text("0 个文档")
                page.locator("#rules").click();submit();expect(page.locator("#ruleName")).to_be_visible()
                page.locator("#ruleName").fill("Core Rule");page.locator("#ruleQuery").fill("body:数据库检索");page.locator("#ruleValue").fill("整理");submit()
                expect(page.locator("#message")).to_contain_text("尚未执行")
                page.locator("#rules").click();page.locator("#ruleChoice").select_option(index=1);submit()
                expect(page.locator("#title")).to_contain_text("预演")
                submit();expect(page.locator("#list")).to_contain_text("Browser Core.md")
                page.locator("#intelligence").click();expect(page.locator("#title")).to_contain_text("分类建议");page.locator("#cancel").click()
                page.locator("#nav button").filter(has_text="项目资料").click()
                page.locator("#file").set_input_files({"name":"browser.pdf","mimeType":"application/pdf","buffer":fixture()})
                expect(page.locator("#reader")).to_contain_text("browser.pdf")
                page.locator("#pdfView").click();expect(page.locator("#pdfPage")).to_have_text("1 / 2")
                page.wait_for_function("document.getElementById('pdfImage').naturalWidth > 0")
                page.locator("#pdfOCR").click();expect(page.locator("#ocrText")).to_have_value("EVA SAMPLE\n")
                page.locator("#pdfNext").click();expect(page.locator("#pdfPage")).to_have_text("2 / 2")
                page.locator("#cancel").click()
                page.locator("#logout").click();expect(page.locator("#login")).to_be_visible()
                assert not errors,errors
                browser.close()
                print("PASS: real Chromium login, create, extraction, search, refresh, smart group, rule, intelligence, PDF upload/render/OCR, logout")
        finally:
            server.should_exit=True;worker.join(10);sock.close()
if __name__=="__main__":main()
