from pathlib import Path
import json,re,threading,sys
from collections import Counter
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parent
cats=['Blockchains','Cryptography','Economics','Fun','General','Gitcoin','Math','Philosophy','Translations']
posts=json.loads((R/'data/posts.json').read_text(encoding='utf-8'))
for post in posts:
 raw=(R/'source_posts'/post['file']).read_text(encoding='utf-8')
 metadata=re.search(r'^\[category\]:\s*<>\s*\((.*?)\)',raw,re.M|re.I)
 assert metadata,post['file']
 expected=list(dict.fromkeys(next(c for c in cats if c.lower()==v.strip().lower()) for v in metadata.group(1).split(',') if v.strip()))
 assert post['categories']==expected,post['file']
srv=None
if len(sys.argv)>1:base=sys.argv[1].rstrip('/')
else:
 class Handler(SimpleHTTPRequestHandler):
  def log_message(self,*a):pass
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(R)));threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
counts=Counter(c for p in posts for c in p['categories']);errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');ctx=b.new_context();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base+'/');page.wait_for_selector('.chip[data-theme]')
 assert page.locator('.chip[data-theme]').all_text_contents()==cats
 for cat in cats:
  page.locator(f'.chip[data-theme="{cat}"]').click()
  ids=page.locator('.nav-item').evaluate_all('(els)=>els.map(e=>e.dataset.slug)')
  assert set(ids)=={p['slug'] for p in posts if cat in p['categories']},cat
  assert page.locator('#count').inner_text()==f'{counts[cat]} / {len(posts)}'
  for tags in page.locator('#homeCards .meta-row').all_text_contents():assert cat in tags,(cat,tags)
  page.locator(f'.chip[data-theme="{cat}"]').click()
 page.click('#resetBtn')
 for route in ['/','/about.html','/rights.html','/privacy.html','/catalog.html']:
  page.goto(base+route);page.wait_for_selector('.site-footer')
  if route=='/':page.wait_for_selector('#main .hero')
  assert page.locator('html').get_attribute('lang')=='en'
  assert not re.search('[А-Яа-яЁё]',page.locator('body').inner_text()),route
  assert page.locator('.footer-name').first.inner_text()=='Azamat Safarov'
  attrs=page.evaluate('[...document.querySelectorAll("*")].flatMap(e=>["aria-label","placeholder","content"].map(a=>e.getAttribute(a)||""))')
  assert not any(re.search('[А-Яа-яЁё]',v) for v in attrs),route
 for post in posts:
  res=ctx.request.get(base+'/content/'+post['slug']+'.html');assert res.ok
  local=(R/'content'/(post['slug']+'.html')).read_bytes();assert res.body()==local,post['slug']
 assert ctx.request.get(base+'/data/posts.json').json()==posts
 b.close()
if srv:srv.shutdown()
assert not errors,errors
report={'base':base,'articles':len(posts),'source_categories_verified':True,'category_counts':dict(counts),'nine_filters_verified':True,'english_ui_verified':True,'all_published_article_bytes_match':True,'page_errors':errors}
(R/('english-categories-live.json' if len(sys.argv)>1 else 'english-categories-local.json')).write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report,indent=2))
