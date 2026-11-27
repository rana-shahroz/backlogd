"""Multi-platform selection, release sorting, collection art, and metadata visibility."""
import json
from playwright.sync_api import sync_playwright,expect
seed=json.load(open('seed.json'))
with sync_playwright() as p:
 b=p.chromium.launch();page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:44871',wait_until='networkidle')
 page.locator('#platform-summary').click()
 for platform in ['PS4','Switch']:page.locator(f'#platform-filter input[value="{platform}"]').check()
 expected=[g for g in seed['games'] if any(c['platform'] in ['PS4','Switch'] for c in g['copies'])]
 expect(page.locator('.game-card')).to_have_count(len(expected));expect(page.locator('#platform-summary')).to_have_text('PS4 + Switch')
 page.locator('#platform-summary').click();page.locator('#access-filter').select_option('plus')
 expected=[g for g in expected if any(c['ownership'].startswith('PS Plus') for c in g['copies'])]
 expect(page.locator('.game-card')).to_have_count(len(expected))
 page.locator('#sort').select_option('release-desc');ids=page.locator('.card-open').evaluate_all('(xs)=>xs.map(x=>x.dataset.open)');byid={g['id']:g for g in expected};years=[byid[x].get('releaseYear') for x in ids];known=[y for y in years if y is not None];assert known==sorted(known,reverse=True);assert all(y is None for y in years[len(known):])
 page.locator('#clear-filters').click();expect(page.locator('.game-card')).to_have_count(841);expect(page.locator('#platform-summary')).to_have_text('All platforms');assert page.locator('.card-score').count()>=124
 page.screenshot(path='/tmp/backlogd-library-new.png')
 page.locator('[data-view="collections"]').click();assert page.locator('.collection-card img').count()>=40;page.wait_for_function("Array.from(document.querySelectorAll('.collection-card img')).filter(x=>x.getBoundingClientRect().top<innerHeight).every(x=>x.complete&&x.naturalWidth>0)");page.screenshot(path='/tmp/backlogd-collections-new.png')
 page.locator('[data-collection="Final Fantasy"]').click();assert page.locator('.game-card').count()>5
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path='/tmp/backlogd-mobile-new.png');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors;b.close();print('PASS: multi-platform, combined filters, release sorting, scores, collection cards and mobile width')
