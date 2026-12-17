from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
import threading,json,hashlib,sys,re
ROOT=Path(__file__).resolve().parent
SOURCE=Path('C:/Users/akuta/vbuterin-blog-source')
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=None
base=sys.argv[1].rstrip('/') if len(sys.argv)>1 else None
if not base:
 srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)));threading.Thread(target=srv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{srv.server_port}'
posts=json.loads((ROOT/'data/posts.json').read_text(encoding='utf-8'))
source={p.name for p in (SOURCE/'posts').glob('*.md')}
assert source=={p['file'] for p in posts}
assert all((SOURCE/'posts'/p['file']).read_bytes()==(ROOT/'source_posts'/p['file']).read_bytes() for p in posts)
rows=[];errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome');page=b.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(base,wait_until='load');page.wait_for_function('POSTS.length>0')
 for post in posts:
  page.evaluate('slug=>openPost(slug)',post['slug'])
  ims=page.evaluate('''async()=>{await Promise.all([...document.querySelectorAll('#main img')].map(i=>i.decode().catch(()=>{})));return [...document.querySelectorAll('#main img')].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0}));}''')
  expected=BeautifulSoup((ROOT/'content'/(post['slug']+'.html')).read_text(encoding='utf-8'),'html5lib').select_one('.reader')
  expected=BeautifulSoup(page.locator('#main .reader').evaluate('(e)=>e.outerHTML'),'html5lib').get_text()
  original=BeautifulSoup((ROOT/'content'/(post['slug']+'.html')).read_text(encoding='utf-8'),'html5lib').select_one('.reader').get_text()
  norm=lambda s:re.sub(r'\s+','',s)
  if norm(expected)!=norm(original):
   import difflib
   print(post['slug'], list(difflib.unified_diff(norm(original).splitlines(),norm(expected).splitlines()))[0:8])
   (ROOT/'text-diff-debug.json').write_text(json.dumps({'slug':post['slug'],'original':original,'actual':expected}),encoding='utf-8')
   raise AssertionError(post['slug'])
  actual_html=page.locator('#main .reader').evaluate('(e)=>e.outerHTML')
  parsed=BeautifulSoup(actual_html,'html5lib')
  assert not any('data:image' in str(t) or re.search(r'!\[[^\]]*\]\(',str(t)) for t in parsed.find_all(string=True)),post['slug']
  source_text=(ROOT/'source_posts'/post['file']).read_text(encoding='utf-8')
  expected_images=len(re.findall(r'!\[[^\]]*\]\(',source_text))+len(re.findall(r'<img\b',source_text,re.I))
  assert len(ims)+page.locator('#main .missing-image').count()==expected_images,(post['slug'],expected_images,len(ims))
  rows.append({'slug':post['slug'],'images':ims,'source_image_count':expected_images,'svg_count':page.locator('#main svg').count(),'missing_sources':page.locator('#main .missing-image').count()})
 page.fill('#search','balance of power');assert page.locator('.nav-item').count()>0
 page.click('#resetBtn');assert page.locator('.nav-item').count()==len(posts)
 # Check direct route and regression of copied article content.
 page.goto(base+'/content/balance_of_power.html',wait_until='load');assert page.locator('h1').inner_text()=='Balance of power'
 assert page.evaluate('async()=>{await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})));return [...document.images].every(i=>i.naturalWidth>0);}')
 b.close()
if srv:srv.shutdown()
broken=[{'slug':r['slug'],**im} for r in rows for im in r['images'] if not im['ok']]
report={'base':base,'source_commit':__import__('subprocess').check_output(['git','-C',str(SOURCE),'rev-parse','HEAD'],text=True).strip(),'posts':len(posts),'source_bytes_identical':True,'article_render_text_matches':True,'image_references':sum(len(r['images']) for r in rows),'unique_image_assets':len({i['src'] for r in rows for i in r['images']}),'unresolved_image_references':sum(r['missing_sources'] for r in rows),'broken':broken,'page_errors':errors,'rows':rows}
(ROOT/('audit-production.json' if len(sys.argv)>1 else 'audit-local.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='rows'},indent=2))
assert not broken and not errors
