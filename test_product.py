from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
import threading,json,sys
R=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=None
if len(sys.argv)>1:base=sys.argv[1].rstrip('/')
else:
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(R)));threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
rows=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');ctx=b.new_context(permissions=['clipboard-read','clipboard-write']);page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 for width in [320,390,820,1440]:
  page.set_viewport_size({'width':width,'height':1000})
  for route in ['/','/about.html','/rights.html','/privacy.html','/catalog.html','/content/balance_of_power.html']:
   page.goto(base+route,wait_until='load')
   if route=='/':page.wait_for_selector('#main .hero')
   assert page.locator('head link[rel="icon"]').count()==1
   assert page.locator('meta[property="og:image"]').get_attribute('content').endswith('/social-card.png')
   assert page.locator('.site-footer').filter(has=page.locator('.footer-name')).count()>=1
   w=page.evaluate('({width:innerWidth,scroll:document.documentElement.scrollWidth})')
   assert w['scroll']<=w['width'],(width,route,w)
   rows.append({'width':width,'route':route,'overflow':False})
  page.goto(base+'/#balance_of_power');page.wait_for_selector('#main .reader')
  assert page.locator('#main img').count()==9
  assert 'data:image' not in page.locator('#main').inner_text()
  page.click('#main .share-article');page.wait_for_function('document.querySelector(".share-status").textContent.length>0')
  assert page.locator('.share-status').inner_text()=='Link copied'
  if width<=820:
   page.click('#menuToggle');assert page.locator('#sidebar').is_visible();page.fill('#search','balance of power');page.locator('.nav-item').first.click();assert not page.locator('#sidebar').is_visible()
  if width in [390,1440]:
   page.goto(base+'/');page.wait_for_selector('#main .hero');page.screenshot(path=str(R/f'product-home-{width}.png'),full_page=True)
   page.goto(base+'/#balance_of_power');page.wait_for_selector('#main .reader');page.locator('#main img').first.scroll_into_view_if_needed();page.screenshot(path=str(R/f'product-article-{width}.png'))
 # Links and integrity of public non-article pages.
 for path in ['favicon.svg','favicon.ico','apple-touch-icon.png','social-card.png','product.css','product.js','sitemap.xml','robots.txt']:
  res=ctx.request.get(base+'/'+path);assert res.ok,path
  assert res.body()==(R/path).read_bytes(),path
 page.goto(base+'/privacy.html'); assert page.locator('iframe').count()==0
 page.goto(base+'/catalog.html');assert page.locator('.source-catalog li').count()==176
 b.close()
if srv:srv.shutdown()
assert not errors,errors
report={'base':base,'layout_checks':rows,'errors':errors,'icons_social_assets_hashes_match':True,'deep_links_share_mobile_menu':True,'catalog_count':176}
(R/('product-audit-live.json' if len(sys.argv)>1 else 'product-audit-local.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
