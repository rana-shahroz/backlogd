"""Existing browser migration after the complete PlayStation screenshot reimport."""
import json,subprocess
from playwright.sync_api import sync_playwright,expect
old=json.loads(subprocess.check_output(['git','show','74f535c:seed.json']))
for g in old['games']:
 if g['title']=='EA SPORTS FC 26':g.update(status='Playing',rating=9,notes='Keep personal note',playthroughs=[{'id':'p','notes':'Keep journal'}])
with sync_playwright() as p:
 b=p.chromium.launch();page=b.new_page();page.goto('http://127.0.0.1:44871',wait_until='domcontentloaded');expect(page.locator('.game-card')).to_have_count(880)
 page.evaluate('(x)=>{localStorage.setItem("backlogd-library-v1",JSON.stringify(x));localStorage.removeItem("backlogd-ps-review");}',old);page.reload(wait_until='domcontentloaded');expect(page.locator('.game-card')).to_have_count(880)
 saved=page.evaluate('JSON.parse(localStorage.getItem("backlogd-library-v1")).games');fc=next(g for g in saved if g['title']=='EA SPORTS FC 26');assert fc['status']=='Playing' and fc['rating']==9 and fc['notes']=='Keep personal note' and fc['playthroughs'][0]['notes']=='Keep journal'
 assert {c['platform'] for c in fc['copies'] if c['ownership']=='Digital'}=={'PS4','PS5'}
 for title in ['Eternights','Tales of Arise','Tainted Grail: The Fall of Avalon']:
  g=next(g for g in saved if g['title']==title);assert any(c['platform']=='PS5' and c['ownership']=='Digital' for c in g['copies'])
 assert not any(g['id']=='library-farcry-6' for g in saved)
 page.reload(wait_until='domcontentloaded');expect(page.locator('.game-card')).to_have_count(880);b.close();print('PASS: old browser library upgraded, new PS ownership and titles present, progress/ratings/journal preserved, no repeated migration duplicates.')
