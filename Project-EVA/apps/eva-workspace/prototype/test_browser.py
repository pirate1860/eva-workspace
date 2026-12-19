from pathlib import Path
import json, os
ui=Path(__file__).with_name('index.html')
root=ui.parent
# Exercise actual Chromium browser interactions using Playwright.
from playwright.sync_api import sync_playwright
import traceback
checks=[]
def check(name,fn):
    fn(); checks.append(name)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('EVA_CHROMIUM_PATH') or None,headless=True)
    page=browser.new_page(viewport={'width':1440,'height':900})
    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(ui.as_uri())
    def expect_text(sel,text):
        assert text in page.locator(sel).inner_text(), (sel,text,page.locator(sel).inner_text())
    check('initial workspace',lambda:expect_text('#viewCount','3 个文档'))
    page.screenshot(path=str(root/'EVA_Workspace_V0.0.7_Preview.png'),full_page=True)
    def new_doc():
        page.click('#new'); page.fill('#name','测试文档.md'); page.fill('#text','测试内容 alpha'); page.select_option('#target','项目资料'); page.click('#confirm'); expect_text('#reader','测试内容 alpha')
    check('create document',new_doc)
    ident=page.locator('.item.selected').get_attribute('data-id')
    def replicate():
        page.click('#replicate'); page.select_option('#target','参考文献'); page.click('#confirm'); page.click('[data-view="参考文献"]'); assert page.locator(f'[data-id="{ident}"]').count()==1
        page.click(f'[data-id="{ident}"]')
    check('replicate identity',replicate)
    def edit():
        page.click('#edit'); page.fill('#editor','测试内容 beta'); page.click('#save'); page.click('[data-view="项目资料"]'); page.click(f'[data-id="{ident}"]'); expect_text('#reader','测试内容 beta')
    check('shared edit',edit)
    def history():
        page.click('[data-tab="版本"]'); expect_text('#inspector','v2'); page.click('[data-version="0"]'); assert page.locator('#fields textarea').input_value()=='测试内容 alpha'; page.click('#cancel')
    check('version history',history)
    def duplicate():
        page.click('#duplicate'); page.select_option('#target','个人笔记'); page.click('#confirm'); assert page.locator('.item.selected').get_attribute('data-id')!=ident
        expect_text('#reader','测试内容 beta')
    check('independent copy',duplicate)
    copyid=page.locator('.item.selected').get_attribute('data-id')
    def independent_edit():
        page.click('#edit'); page.fill('#editor','独立副本 gamma'); page.click('#save'); page.click('[data-view="项目资料"]'); page.click(f'[data-id="{ident}"]'); expect_text('#reader','测试内容 beta')
    check('copy isolation',independent_edit)
    def tags():
        page.click('[data-tab="信息"]'); page.click('#editTags'); page.fill('#tagInput','验证, 测试'); page.click('#confirm'); expect_text('#inspector','验证')
    check('tag editing',tags)
    def favorite():
        page.click('#fav'); page.click('[data-view="收藏"]'); assert page.locator(f'[data-id="{ident}"]').count()==1
    check('favorites',favorite)
    def search():
        page.fill('#search','独立副本 gamma'); assert page.locator(f'[data-id="{copyid}"]').count()==1; assert page.locator(f'[data-id="{ident}"]').count()==0; page.click('#clearSearch')
    check('global search',search)
    def remove():
        page.click('[data-view="项目资料"]'); page.click(f'[data-id="{ident}"]'); page.click('#remove'); page.select_option('#target','项目资料'); page.click('#confirm')
        page.click('[data-view="参考文献"]'); page.click(f'[data-id="{ident}"]'); expect_text('#reader','测试内容 beta')
        page.click('#remove'); page.click('#confirm'); page.click('[data-view="回收站"]'); assert page.locator(f'[data-id="{ident}"]').count()==1
    check('remove placement and trash',remove)
    def restore():
        page.click(f'[data-id="{ident}"]'); page.click('#restore'); page.select_option('#target','收件箱'); page.click('#confirm'); assert page.locator(f'[data-id="{ident}"]').count()==1
    check('restore identity',restore)
    def import_file():
        page.locator('#file').set_input_files({'name':'sample.txt','mimeType':'text/plain','buffer':b'file import example'})
        page.get_by_text('sample.txt',exact=True).first.wait_for(); expect_text('#reader','file import example'); page.click('#tasks'); expect_text('#fields','sample.txt'); page.click('#cancel')
    check('local import and task log',import_file)
    def reload():
        page.reload(); page.click('[data-view="收件箱"]'); assert page.locator(f'[data-id="{ident}"]').count()==1; expect_text('#list','sample.txt')
    check('browser persistence',reload)
    def export():
        with page.expect_download() as dl: page.click('#export')
        d=dl.value; assert d.suggested_filename=='EVA_workspace_demo.json'; data=json.loads(Path(d.path()).read_text()); assert any(x['id']==ident for x in data['docs'])
    check('JSON export',export)
    def context():
        page.locator(f'[data-id="{ident}"]').click(button='right'); assert page.locator('#context').is_visible(); page.locator('[data-action="rename"]').click(); page.fill('#name','已重命名.md'); page.click('#confirm'); expect_text('#list','已重命名.md')
    check('context menu rename',context)
    assert not errors,errors
    check('no page errors',lambda:None)
    # fresh small screen; navigation and reading
    mobile=browser.new_page(viewport={'width':390,'height':844})
    mobile.goto(ui.as_uri()); mobile.locator('.item').first.click(); assert mobile.locator('#reader').is_visible(); mobile.click('#back'); assert not mobile.locator('#reader').is_visible()
    checks.append('mobile reader navigation')
    browser.close()
print(len(checks),'browser scenarios passed:',checks)