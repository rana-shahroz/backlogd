"""Browser regression: sorting changes card order, persists, handles missing values.
Run against the local server on 44871.
"""
from playwright.sync_api import sync_playwright, expect
import json
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);page=b.new_page();errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:44871',wait_until='networkidle')
 seed=json.load(open('seed.json'));old=next(g.copy() for g in seed['games'] if g.get('hltb',{}).get('main') is not None)
 expected=old['hltb'];old['hltb']={'main':None,'extra':None,'complete':None};old['hltbUrl']='';old['notes']='Keep my journal notes';old['rating']=9
 page.evaluate('(data)=>localStorage.setItem("backlogd-library-v1",JSON.stringify(data))',{'version':1,'games':[old]});page.reload(wait_until='networkidle')
 saved=page.evaluate('JSON.parse(localStorage.getItem("backlogd-library-v1"))').get('games')[0]
 assert saved['hltb']==expected and saved['notes']=='Keep my journal notes' and saved['rating']==9
 fixture={'version':1,'games':[
  {'id':'qa-unknown','title':'A unknown'},
  {'id':'qa-short','title':'B short','rating':7,'metacritic':90,'hltb':{'main':2,'extra':4,'complete':8}},
  {'id':'qa-long','title':'C long','rating':9,'metacritic':70,'hltb':{'main':20,'extra':40,'complete':80}}]}
 page.evaluate('(data)=>localStorage.setItem("backlogd-library-v1",JSON.stringify(data))',fixture);page.reload(wait_until='networkidle')
 def order():return page.locator('.card-name').all_text_contents()
 assert order()==['A unknown','B short','C long']
 for value,expected in [('title-desc',['C long','B short','A unknown']),('length',['B short','C long','A unknown']),('length-desc',['C long','B short','A unknown']),('extra',['B short','C long','A unknown']),('complete-desc',['C long','B short','A unknown']),('rating',['C long','B short','A unknown']),('metacritic',['B short','C long','A unknown'])]:
  page.locator('#sort').select_option(value);assert order()==expected,(value,order())
 page.reload(wait_until='networkidle');expect(page.locator('#sort')).to_have_value('metacritic');assert order()==['B short','C long','A unknown']
 page.locator('#sort').select_option('length');expect(page.locator('#sort-note')).to_contain_text('2 of 3')
 page.locator('#search').fill('unknown');expect(page.locator('#sort-note')).to_contain_text('No values recorded')
 page.locator('#search').fill('short');page.locator('.card-open').click();expect(page.locator('.metric').nth(1)).to_contain_text('2h');expect(page.locator('.metric').nth(2)).to_contain_text('4h');expect(page.locator('.metric').nth(3)).to_contain_text('8h')
 page.get_by_role('button',name='Close game',exact=True).click()
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 assert not errors,errors
 b.close();print('PASS: sort order, all time categories, unknowns last, filter feedback, reload preference, detail hours, mobile layout.')
