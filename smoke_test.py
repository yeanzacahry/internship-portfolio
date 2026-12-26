"""Local UI smoke test; requires Python Playwright and installed Chromium."""
from pathlib import Path
import os, json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,executable_path=os.environ.get("CHROMIUM_PATH") or None,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1280,"height":900},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"arena-duel.html").as_uri())
    assert page.get_by_role("heading",name="准备进入试炼").is_visible()
    page.get_by_role("button",name="开始战斗").click()
    page.wait_for_timeout(750)
    assert not page.locator("#overlay").is_visible()
    page.keyboard.press("j")
    page.keyboard.press("k")
    page.wait_for_timeout(450)
    assert int(page.locator("#events").inner_text())>=3
    page.screenshot(path=str(root/"arena-preview.png"),full_page=True)
    page.get_by_role("button",name="暂停").click()
    assert page.get_by_role("heading",name="战斗暂停").is_visible()
    before=page.locator("#state").inner_text()
    page.wait_for_timeout(200)
    assert page.locator("#state").inner_text()==before
    with page.expect_download() as dl:
        page.get_by_role("button",name="导出事件 JSON").click()
    export=json.loads(Path(dl.value.path()).read_text())
    assert export["schema"]=="echo-arena/v1" and export["variant"]=="A"
    assert any(e["type"]=="attack_start" for e in export["events"])
    assert any(e["type"]=="dash" for e in export["events"])
    page.locator("#preset").select_option("B")
    assert page.get_by_role("heading",name="版本已切换").is_visible()
    page.get_by_role("button",name="开始战斗").click()
    page.wait_for_timeout(100)
    assert "版本 B" in page.locator("#state").inner_text()
    assert not errors, errors
    browser.close()
print("PASS: start, keyboard attack/dash, pause frozen clock, JSON export, variant switching; no page errors")
