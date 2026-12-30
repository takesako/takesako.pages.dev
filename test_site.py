from pathlib import Path
from urllib.parse import urlsplit
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
import subprocess,sys,time,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent; PUBLIC=ROOT/'public'
urls=[]
for f in PUBLIC.rglob('index.html'):
 soup=BeautifulSoup(f.read_text(),'html.parser'); url='/' + f.parent.relative_to(PUBLIC).as_posix().replace('.','')
 url=url.rstrip('/')+'/'
 if url=='//':url='/'
 urls.append(url)
 assert soup.find('link',rel='canonical')['href']=='https://takesako.pages.dev'+url, f
 alts=soup.find_all('link',hreflang=True); assert {a['hreflang'] for a in alts}=={'ja','en','x-default'},f
 for el in soup.find_all(['a','img','script','link']):
  link=el.get('href') or el.get('src') or ''
  if not link.startswith('/'):continue
  p=PUBLIC/urlsplit(link).path.lstrip('/')
  assert p.exists(), (f,link)
  if p.is_dir():assert (p/'index.html').exists(),(f,link)
 if url.startswith(('/ja/','/en/')):
  assert len(soup.select('main.viewport'))==1, f
  assert len(soup.select('h1'))==1,f
  assert soup.html['lang']==url.split('/')[1]
  other='en' if soup.html['lang']=='ja' else 'ja'
  assert soup.select_one(f'[data-lang-link="{other}"]')['href']=='/'+other+'/'+url.split('/',2)[2]
assert len(urls)==48
ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
locs=[n.text for n in ET.parse(PUBLIC/'sitemap.xml').findall('s:url/s:loc',ns)]
assert set(locs)=={'https://takesako.pages.dev'+u for u in urls}
print('48 routes, canonical/hreflang, assets, internal links and sitemap passed.')
server=subprocess.Popen([sys.executable,'-m','http.server','8765','--bind','127.0.0.1','--directory',str(PUBLIC)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
try:
 time.sleep(.4)
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
  errors=[]
  ctx=browser.new_context(viewport={'width':1440,'height':900},locale='ja-JP',color_scheme='light')
  page=ctx.new_page();page.on('pageerror',lambda err:errors.append(str(err)))
  base='http://127.0.0.1:8765'
  page.goto(base+'/ja/');page.wait_for_timeout(300)
  assert page.locator('h1').inner_text()=='竹迫 良範'
  assert page.locator('.screen-canvas').count()==1
  page.screenshot(path='/mnt/data/takesako-v2-light.png')
  page.locator('[data-theme-picker]').select_option('dark');assert page.locator('html').get_attribute('data-theme')=='dark'
  page.screenshot(path='/mnt/data/takesako-v2-dark.png')
  page.locator('[data-page-link="library"]').click();assert page.url.endswith('/ja/library/')
  page.locator('[data-lang-link="en"]').click();assert page.url.endswith('/en/library/')
  assert page.locator('html').get_attribute('lang')=='en'
  assert page.locator('html').get_attribute('data-theme')=='dark'
  page.locator('[data-search]').fill('zzzz-no-result');assert page.locator('[data-count]').inner_text()=='0'
  page.locator('[data-search]').fill('');assert int(page.locator('[data-count]').inner_text())>0
  page.goto(base+'/arcade/');page.wait_for_url('**/en/arcade/')
  page.locator('.game-card h3 a').first.click();assert page.url.endswith('/en/arcade/hexagon3d/')
  page.locator('[data-lang-link="ja"]').click();assert page.url.endswith('/ja/arcade/hexagon3d/')
  page.goto(base+'/support/?lang=en');page.wait_for_url('**/en/support/')
  # fresh visitors get a real two-language selection, no forced redirect
  fresh=browser.new_context(viewport={'width':390,'height':844},locale='ja-JP',color_scheme='light');mobile=fresh.new_page();mobile.goto(base+'/arcade/');assert mobile.url.endswith('/arcade/');assert mobile.locator('[data-choose-lang]').count()==2
  mobile.locator('[data-choose-lang="ja"]').click();assert mobile.url.endswith('/ja/arcade/')
  mobile.goto(base+'/ja/');mobile.wait_for_timeout(250)
  assert mobile.evaluate('getComputedStyle(document.querySelector(".desktop-stage"),"::after").backgroundImage')=='none'
  assert mobile.locator('h1').is_visible()
  assert mobile.locator('.topbar').is_visible()
  assert mobile.locator('.game-card').first.is_visible()
  mobile.screenshot(path='/mnt/data/takesako-v2-mobile.png')
  assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth')
  # Standalone offline preview: correct hash route, same page language switch, no broken assets
  preview=ctx.new_page();preview.on('pageerror',lambda err:errors.append(str(err)));preview.goto((ROOT/'preview.html').as_uri());preview.locator('[data-preview-shell="ja"] [data-page-link="arcade"]').click();assert preview.url.endswith('#ja/arcade')
  preview.locator('[data-preview-shell="ja"] [data-lang-link="en"]').click();assert preview.url.endswith('#en/arcade')
  assert preview.locator('html').get_attribute('lang')=='en'
  assert not errors,errors
  print('Browser tests passed: desktop, mobile, themes, language links, filters, deep game routes, locale selectors, offline preview.')
  browser.close()
finally:server.terminate();server.wait(timeout=5)
