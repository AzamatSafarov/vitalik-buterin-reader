"""Deterministic image localization with explicit unresolved provenance."""
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse,unquote
from PIL import Image
from io import BytesIO
import base64,hashlib,json
ROOT=Path(__file__).resolve().parent

def localize(body):
 soup=BeautifulSoup(body,'html.parser')
 # Recover Markdown images in malformed upstream HTML table blocks.
 import re,markdown
 for node in list(soup.find_all(string=True)):
  if node.parent.name not in ('code','pre','script','style') and re.search(r'!\[[^\]]*\]\(',str(node)):
   rendered=BeautifulSoup(markdown.markdown(str(node),extensions=['extra']),'html.parser')
   node.replace_with(*list(rendered.contents))
 manifest=json.loads((ROOT/'remote-assets-manifest.json').read_text(encoding='utf-8'))
 remote={r['url']:r['local'] for r in manifest if 'local' in r}
 for im in soup.find_all('img'):
  src=im.get('src','')
  if src.startswith('data:'):
   head,payload=src.split(',',1)
   data=base64.b64decode(payload) if ';base64' in head else unquote(payload).encode()
   if b'<svg' in data[:1000]: suffix='.svg'
   else:
    image=Image.open(BytesIO(data));image.verify()
    suffix={'JPEG':'.jpg','PNG':'.png','GIF':'.gif','WEBP':'.webp'}.get(image.format,'.img')
   target='images/_embedded/'+hashlib.sha256(data).hexdigest()+suffix
   p=ROOT/target;p.parent.mkdir(exist_ok=True);p.write_bytes(data)
   im['src']='/'+target
  elif src in remote:
   im['data-original-src']=src;im['src']='/'+remote[src]
  elif src.startswith(('http:','https:','//')):
   # Only official blog domains can resolve against its image tree.
   parsed=urlparse(src)
   if parsed.hostname in ('vitalik.ca','vitalik.eth.limo') and '/images/' in parsed.path:
    target='images/'+parsed.path.split('/images/',1)[1]
    if (ROOT/unquote(target)).is_file(): im['src']='/'+target;continue
   figure=soup.new_tag('figure',attrs={'class':'missing-image','data-original-src':src})
   text=soup.new_tag('figcaption');text.string='Изображение недоступно у исходного поставщика. '
   a=soup.new_tag('a',href=src);a.string='Исходная ссылка';text.append(a)
   if im.get('alt'): text.append(' · '+im['alt'])
   figure.append(text);im.replace_with(figure)
  else:
   clean=unquote(urlparse(src).path)
   if 'images/' in clean: clean='images/'+clean.split('images/',1)[1]
   else: clean=str((Path('content')/clean).as_posix())
   p=ROOT/clean
   if not p.is_file():
    for suffix in ('.png','.jpg','.jpeg','.gif','.webp','.svg'):
     alt=p.with_suffix(suffix)
     if alt.is_file(): p=alt;clean=p.relative_to(ROOT).as_posix();break
   if not p.is_file(): raise FileNotFoundError(src)
   im['src']='/'+clean
 return str(soup)
