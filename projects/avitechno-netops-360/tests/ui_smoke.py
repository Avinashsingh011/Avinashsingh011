"""Optional browser QA: requires Playwright installed; app has no such dependency."""
import tempfile, threading, sys
from pathlib import Path
from app import AppServer, Store
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
    srv=AppServer(0,Store(Path(td)/'test.sqlite'),{'127.0.0.1'})
    thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
    url=f'http://127.0.0.1:{srv.server_address[1]}'
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
            page=browser.new_page(viewport={'width':1440,'height':1040}); errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(url);page.wait_for_selector('#target option',state='attached')
            page.get_by_role('button',name='Live checks').click();page.locator('#port').fill(str(srv.server_address[1]));page.locator('#tcp-ok').check();page.locator('#tcp').click()
            page.wait_for_function("document.querySelector('#last-check').innerText.includes('OK')")
            page.get_by_role('button',name='Evidence import').click();page.locator('#sample').click();page.locator('#sanitized').check();page.locator('#save-import').click();page.wait_for_function("document.querySelector('#import-result').innerText.includes('2 validated')")
            page.get_by_role('button',name='Overview').click();page.wait_for_function("document.querySelector('#total').innerText==='3'")
            assert page.locator('#history tr').count()==3
            page.screenshot(path=str(ROOT/'tests'/'console-desktop.png'),full_page=True)
            page.get_by_role('button',name='16-tool catalogue').click();assert page.locator('.card').count()==16
            page.get_by_role('button',name='Practice labs').click();page.locator('#toggle-fault').click();assert page.locator('.node.fault').count()==1
            page.locator('#toggle-fault').click();assert page.locator('.node.fault').count()==0
            page.set_viewport_size({'width':390,'height':844});page.get_by_role('button',name='Overview').click();page.screenshot(path=str(ROOT/'tests'/'console-mobile.png'),full_page=True)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            assert not errors, errors
            print('UI PASS: startup, real TCP check, fictional import, evidence count, 16 catalog cards, fault injection/recovery, 390px layout, no uncaught errors.')
            browser.close()
    finally:srv.shutdown();srv.server_close();thread.join()
