"""Reviewed library and old-demo migration regression, against local app."""
from playwright.sync_api import sync_playwright, expect
import json
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda x:errors.append(str(x)))
 page.goto('http://127.0.0.1:44871',wait_until='networkidle');expect(page.locator('.game-card')).to_have_count(841)
 page.locator('#search').fill('FINAL FANTASY XIV');expect(page.locator('.game-card')).to_have_count(1);expect(page.locator('.sample-badge')).to_have_text('FREE TRIAL')
 page.locator('.card-open').click();expect(page.locator('#game-dialog')).to_contain_text('Free trial');page.get_by_role('button',name='Close game',exact=True).click()
 page.locator('#search').fill('');page.locator('#access-filter').select_option('physical');assert page.locator('.game-card').count()==23
 page.locator('#access-filter').select_option('');page.locator('#search').fill('Life is Strange Remastered');page.locator('.card-open').click();expect(page.locator('#game-dialog')).to_contain_text('Bundle code (unredeemed)')
 # Editing a progress field must not erase copy metadata or provenance.
 page.locator('#edit-game').click();page.locator('[name="status"]').select_option('Backlog');page.locator('#game-form button[type="submit"]').click();expect(page.locator('#game-dialog')).to_contain_text('Life is Strange Collection');page.get_by_role('button',name='Close game',exact=True).click()
 # Historical entry retains Unspecified platform; no fictional Steam ownership.
 page.locator('#search').fill('Grand Theft Auto VI');page.locator('.card-open').click();expect(page.locator('#game-dialog')).to_contain_text('Unspecified');page.get_by_role('button',name='Close game',exact=True).click()
 old={'version':1,'games':[{'id':'demo-1086940','title':'Baldur’s Gate 3','appid':1086940,'status':'Finished','rating':9,'notes':'My saved notes','sample':True,'copies':[{'platform':'Steam','ownership':'Digital'}],'playthroughs':[{'id':'p1','notes':'My journal'}]}]}
 page.evaluate('(data)=>localStorage.setItem("backlogd-library-v1",JSON.stringify(data))',old);page.reload(wait_until='networkidle');expect(page.locator('#curated-notice')).to_be_visible();page.locator('#load-curated').click();expect(page.locator('.game-card')).to_have_count(841)
 page.locator('#search').fill('Baldur');page.locator('.card-open').click();expect(page.locator('#game-dialog')).to_contain_text('My saved notes');expect(page.locator('#game-dialog')).to_contain_text('My journal');assert 'Steam · Digital' not in page.locator('#game-dialog').inner_text()
 snapshot=page.evaluate('JSON.parse(localStorage.getItem("backlogd-library-v1"))');bg=next(g for g in snapshot['games'] if g['title']=="Baldur's Gate 3");assert bg['rating']==9;assert bg['status']=='Finished';assert page.evaluate('!!localStorage.getItem("backlogd-library-v1-before-curated-import")')
 page.get_by_role('button',name='Close game',exact=True).click();page.locator('#search').fill('');page.screenshot(path='/tmp/backlogd-real-desktop.png')
 phone=b.new_page(viewport={'width':390,'height':844},is_mobile=True);phone.goto('http://127.0.0.1:44871',wait_until='networkidle');assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth');phone.screenshot(path='/tmp/backlogd-real-mobile.png')
 assert not errors,errors
 print('PASS: real import, trial, physical filter, unredeemed codes, copy metadata editing, historical unknown platform, safe migration, retained ratings/journal, pre-import recovery, phone layout.')
 b.close()
