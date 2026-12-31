
from pathlib import Path
import json, html, re
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/'public'
P=json.loads((ROOT/'source/portfolio.json').read_text())
S={k:[r for r in v if r.get('display')=='disclosed'] for k,v in P['sections'].items()}
LANGS=('ja','en')
PAGES={'home':('ホーム','Home','home'),'arcade':('ゲーム','Games','gamepad'),'lab':('開発・研究','Research','lab'),'library':('業績','Library','book'),'classroom':('教育','Education','school'),'chronicle':('年表','Timeline','clock'),'now':('最近','Now','activity'),'support':('支援','Support','heart'),'about':('プロフィール','About','user')}
CATS={
'research_experience':('経歴','Career','affiliation',['section','job','job_title']),
'research_interests':('研究キーワード','Research interests','keyword',[]),
'research_areas':('研究分野','Research fields','research_field',['discipline']),
'education':('学歴','Education','affiliation',['department','course']),
'committee_memberships':('委員歴','Committees','committee_name',['association']),
'awards':('受賞','Awards','award_name',['award_title','association']),
'published_papers':('論文','Papers','paper_title',['authors','publication_name','volume','number']),
'misc':('MISC','MISC','paper_title',['authors','publication_name','publisher']),
'books_etc':('書籍・出版物','Books','book_title',['authors','publisher']),
'presentations':('講演・発表','Talks','presentation_title',['presenters','event']),
'teaching_experience':('担当授業','Teaching','subject_name',['institution_name']),
'association_memberships':('所属学協会','Memberships','academic_society_name',[]),
'works':('ソフトウェア','Software','work_title',['location']),
'media_coverage':('メディア掲載','Media','media_coverage_title',['publisher','event']),
'academic_contribution':('学術貢献活動','Academic contributions','academic_contribution_title',['promoter'])}
ICONS={'home':'<path d="m3 10 9-7 9 7v10h-6v-6H9v6H3z"/>','gamepad':'<path d="M7 7h10a4 4 0 0 1 4 3l1 6a3 3 0 0 1-5 2l-2-2H9l-2 2a3 3 0 0 1-5-2l1-6a4 4 0 0 1 4-3Z"/><path d="M6 12h5m-2.5-2.5v5M15 11h.01M18 14h.01"/>','lab':'<path d="M9 3h6m-5 0v7l-6 10a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1l-6-10V3M7 16h10"/>','book':'<path d="M4 4h6a3 3 0 0 1 2 1 3 3 0 0 1 2-1h6v15h-6a3 3 0 0 0-2 1 3 3 0 0 0-2-1H4zM12 5v15"/>','school':'<path d="m2 9 10-5 10 5-10 5zm4 3v6l6 3 6-3v-6m4-3v7"/>','clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>','activity':'<path d="M3 12h4l3-7 4 14 3-7h4"/>','heart':'<path d="M12 21 3.8 13A5.2 5.2 0 0 1 11 5.5l1 1 1-1A5.2 5.2 0 0 1 20.2 13Z"/>','user':'<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>','external':'<path d="M13 5h6v6m0-6-9 9m9 0v5H5V5h5"/>','arrow':'<path d="M5 12h14m-6-6 6 6-6 6"/>','search':'<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'}
LOGO='<svg class="site-logo" viewBox="0 0 394 480" aria-hidden="true"><g fill="currentColor"><path d="M183.9 31.25 C213.92 71.83 239.96 112.42 258.95 153 C234.3 178.63 209.37 204.27 184.15 229.9 C156.86 208.6 130.04 187.3 103.2 166 C121.72 121.08 149.69 76.17 183.9 31.25Z"/><path d="M76 179.25 C106.44 202.1 137.96 224.95 167.9 247.8 C100.26 313.38 57.61 378.97 34.25 444.55 C28.99 396.37 34.97 348.18 47.85 300 C57.89 259.75 67.47 219.5 76 179.25Z"/><path d="M297.55 138.7 C299.57 182.47 307.7 226.23 317.9 270 C328.12 314 340.03 358 355.85 402 L329.8 447.2 H62.5 C83.77 393.13 123.19 339.07 168.95 285 C211.87 236.23 252.62 187.47 297.55 138.7Z"/></g></svg>'

def icon(name): return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
def e(x):return html.escape(str(x),quote=True)
def tr(l,j,en):return j if l=='ja' else en
def name(l,p):return PAGES[p][0 if l=='ja' else 1]
def label(l,c):return CATS[c][0 if l=='ja' else 1]
def href(l,p,preview=False):return f'#{l}/{p}' if preview else ('index.html' if p=='home' else p+'.html')
def safeurl(u):
 try:return isinstance(u,str) and urlsplit(u).scheme in ('http','https') and bool(urlsplit(u).hostname)
 except ValueError:return False
def ext(u,t):return f'<a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}{icon("external")}</a>' if safeurl(u) else ''
def val(v,l):
 if isinstance(v,str):return v
 if isinstance(v,list):return ' / '.join(filter(None,[val(i,l) for i in v]))
 if isinstance(v,dict):return val(v.get(l) or v.get('ja') or v.get('en') or v.get('name') or '',l)
 return str(v) if v is not None else ''
def missing(v,l):return isinstance(v,dict) and not v.get(l) and bool(v.get('ja' if l=='en' else 'en'))
def date(r):return next((str(r[k]) for k in ('publication_date','award_date','from_date','from_event_date') if r.get(k)), '')
def period(r,l):
 d=date(r); end=r.get('to_date') or r.get('to_event_date');return (d+ ' – '+ (tr(l,'現在','Present') if end=='9999' else str(end))) if end and d and end!=d else d

def game_art(g):
 if g=='hexagon-3d':
  import math
  poly=''
  for i,rad in enumerate([180,145,111,81,54,28]):
   pts=' '.join(f'{200+rad*math.cos((j*60+i*8)*math.pi/180):.1f},{112+rad*.73*math.sin((j*60+i*8)*math.pi/180):.1f}' for j in range(6));poly+=f'<polygon points="{pts}" fill="none" stroke="{["#d84989","#9052dd","#f66a9c"][i%3]}" stroke-width="{7-i*.45}" stroke-linejoin="round"/>'
  return f'<svg viewBox="0 0 400 225" aria-hidden="true" preserveAspectRatio="xMidYMid slice"><rect width="400" height="225" fill="#1b142d"/>{poly}<circle cx="200" cy="112" r="8" fill="#1b142d"/><path d="m200 150 11 17-22 0z" fill="#fff"/><path d="m20 205h43m274 0h43" stroke="#aa729a" stroke-width="3"/></svg>'
 if g=='tanpo-pops':
  trays=''
  for i,(x,y) in enumerate([(12,39),(149,39),(286,39),(74,119),(211,119)]):
   trays+=f'<g transform="translate({x} {y}) rotate(-5 49 31)"><rect width="101" height="62" rx="6" fill="#ecdfc4" stroke="#b5a894" stroke-width="2"/><rect x="6" y="6" width="89" height="50" rx="4" fill="#f8f3e9"/><path d="M9 15l17-5 7 42-18 1z" fill="#52763b"/><g fill="{["#c64d42","#ee8d6e","#c24f5a"][i%3]}"><rect x="30" y="10" width="25" height="42" rx="7" transform="rotate(-8 42 30)"/><rect x="58" y="10" width="25" height="42" rx="7" transform="rotate(-8 70 30)"/></g><path d="m34 17 17 1m-16 8 17 1m12-11 14 1m-14 9 15 1" stroke="#f5baa2" stroke-width="2" opacity=".8"/><g transform="translate(75 12)"><circle r="12" fill="#f5bd31"/><path d="M0-11V11M-11 0H11M-8-8 8 8M-8 8 8-8" stroke="#ffe579" stroke-width="3"/><circle r="4" fill="#d9941e"/></g></g>'
  return f'<svg viewBox="0 0 400 225" aria-hidden="true" preserveAspectRatio="xMidYMid slice"><rect width="400" height="225" fill="#173f42"/><path d="M0 24H400M0 108H400M0 193H400" stroke="#528b87" stroke-width="7"/><path d="M0 30H400M0 114H400M0 199H400" stroke="#122d30" stroke-width="3"/>{trays}<path d="M0 211H400" stroke="#f7d56f" stroke-width="3"/></svg>'
 return '<svg viewBox="0 0 400 225" aria-hidden="true" preserveAspectRatio="xMidYMid slice"><rect width="400" height="225" fill="#514056"/><circle cx="294" cy="70" r="43" fill="#f4c38e"/><path d="M0 164 85 87 139 137 205 70 296 143 346 114 400 163V225H0Z" fill="#6e5365"/><path d="M0 193 100 132 178 193 292 147 400 193V225H0Z" fill="#3b3b50"/><g stroke="#bf654d" fill="none" stroke-linecap="square"><path d="M121 210V84M279 210V84" stroke-width="13"/><path d="M102 84H298M110 111H290" stroke-width="12"/><path d="M93 70Q200 86 307 70" stroke-width="14"/><path d="M200 84V111" stroke-width="10"/></g></svg>'

def heading(l,p):
 return f'<header class="page-heading"><h1 tabindex="-1">{e(name(l,p))}</h1></header>'

def games(l):
 cards=[]
 for g in P.get('games',[]):
  title=e(val(g.get('title'),l)); desc=e(val(g.get('description'),l)); status=e(val(g.get('status'),l) or '')
  link=''
  if safeurl(g.get('url')): link=f'<a href="{e(g["url"])}" target="_blank" rel="noopener noreferrer">{tr(l,"開く","Open")}{icon("external")}</a>'
  elif status: link=f'<span class="status">{status}</span>'
  cards.append(f'<article class="game-card"><div class="game-art">{game_art(g["id"])}</div><div class="game-info"><h3>{title}</h3><p>{desc}</p><div class="game-foot"><span class="date">{e(g.get("year",""))}</span>{link}</div></div></article>')
 return '<section class="home-section"><div class="section-head"><h2>'+e(name(l,'arcade'))+'</h2></div><div class="games">'+''.join(cards)+'</div></section>'

def record(l,c,r,compact=False):
 titlev=r.get(CATS[c][2]); title=val(titlev,l); meta=' · '.join(filter(None,[val(r.get(k),l) for k in CATS[c][3]])); orig=f'<span class="lang-original">{tr(l,"原文","Original")}</span>' if missing(titlev,l) else ''
 urls = [r.get('url')]
 urls.extend(link.get('@id') for link in r.get('see_also', [])
             if not link.get('label', '').endswith('_image'))
 for field in ('content', 'description', 'summary'):
  for language in LANGS:
   urls.extend(url.rstrip('.,;:!?') for url in
               re.findall(r"""https?://[^\s<>"'（）「」。，、]+""", val(r.get(field), language)))
 links = ''.join(ext(url, urlsplit(url).hostname) for url in dict.fromkeys(urls) if safeurl(url))
 linkhtml = f'<div class="record-links">{links}</div>' if links else ''
 details=''
 if not compact:
  text=' '.join(filter(None,[val(r.get('content'),l),val(r.get('description'),l),val(r.get('summary'),l)]))
  if text:details=f'<p class="record-meta">{e(text[:260])}</p>'
 return f'<article class="record" data-record data-category="{e(c)}" data-year="{e(date(r)[:4])}"><div class="date">{e(period(r,l))}</div><div><h3 class="record-title">{orig}{e(title) or "—"}</h3>{f"<p class=\"record-meta\">{e(meta)}</p>" if meta else ""}{linkhtml}{details}</div></article>'

def group(l,c,items):
 return f'<section class="group" data-group><div class="group-title"><h2>{e(label(l,c))}</h2><span class="count">{len(items)}</span></div><div class="records">'+''.join(record(l,c,r) for r in items)+'</div></section>'

def filters(l,cats=None,years=None):
 sel=''
 if cats:sel=f'<select data-category-select aria-label="{tr(l,"分類","Category")}"><option value="">{tr(l,"すべての分類","All categories")}</option>'+''.join(f'<option value="{c}">{e(label(l,c))}</option>' for c in cats)+'</select>'
 if years:sel+=f'<select data-year-select aria-label="{tr(l,"年","Year")}"><option value="">{tr(l,"すべての年","All years")}</option>'+''.join(f'<option>{y}</option>' for y in years)+'</select>'
 return f'<div class="filters">{sel}<output class="filter-count" data-count aria-live="polite"></output></div>'

def filtered(l,cats):return '<div data-filter-root>'+filters(l)+''.join(group(l,c,sorted(S[c],key=date,reverse=True)) for c in cats)+f'<p class="no-results" data-no-results hidden>{tr(l,"該当する項目はありません。","No matching records.")}</p></div>'

def home(l,preview):
 affiliation=tr(l,'株式会社リクルート / 神山まるごと高等専門学校','Recruit Co., Ltd. / Kamiyama Marugoto College')
 hero=f'<section class="hero"><div><h1 tabindex="-1">takesako</h1><p>{affiliation}</p><div class="hero-links">{ext("https://github.com/takesako","GitHub")}{ext(P["source"]["url"],"researchmap")}</div></div></section>'
 nums={'lab':tr(l,'開発・作品 7件','7 projects'),'library':tr(l,'論文・書籍・講演・メディア 96件','96 publications, talks and media'),'classroom':tr(l,'担当授業 15件','15 courses'),'chronicle':tr(l,'活動履歴','Timeline'),'now':tr(l,'2026年の活動','2026 activities'),'about':tr(l,'経歴・受賞','Career and awards')}
 tiles=''.join(f'<a class="shortcut" href="{href(l,p,preview)}">{icon(PAGES[p][2])}<span class="label"><strong>{name(l,p)}</strong><small>{e(nums[p])}</small></span>{icon("arrow")}</a>' for p in nums)
 return hero+games(l)+f'<section class="home-section"><div class="shortcuts">{tiles}</div></section>'

def content(l,p,preview):
 if p=='home':return home(l,preview)
 h=heading(l,p)
 if p=='arcade':return h+games(l)
 if p=='lab':
  return h+filtered(l,['works'])
 if p=='library':return h+filtered(l,['published_papers','misc','books_etc','presentations','media_coverage'])
 if p=='classroom':return h+filtered(l,['teaching_experience','academic_contribution'])
 if p=='about':
  prof=P['profile']; degrees=prof.get('degrees',[]); degree=''.join(f'<p>{e(val(d.get("degree"),l))} · {e(val(d.get("degree_institution"),l))} · {e(d.get("degree_date",""))}</p>' for d in degrees if d.get('display_degree')=='disclosed')
  return h+f'<div class="about-panel"><section class="support-panel" style="margin-bottom:25px"><h2>{tr(l,"竹迫 良範","Yoshinori TAKESAKO")}</h2>{degree}<div class="hero-links">{ext("https://github.com/takesako","GitHub")}{ext(P["source"]["url"],"researchmap")}</div></section></div>'+filtered(l,['research_experience','education','awards','committee_memberships','association_memberships'])
 if p=='chronicle':
  items=sorted([(c,r) for c in S for r in S[c] if date(r)],key=lambda item:date(item[1]),reverse=True); years=sorted({date(r)[:4] for c,r in items},reverse=True); cats=[c for c in S if any(date(r) for r in S[c])]
  return h+'<div data-filter-root>'+filters(l,cats,years)+''.join(f'<section class="group" data-group><div class="group-title"><h2>{e(y)}</h2></div><div class="records">'+''.join(record(l,c,r,True) for c,r in items if date(r)[:4]==y)+'</div></section>' for y in years)+f'<p class="no-results" data-no-results hidden>{tr(l,"該当する項目はありません。","No matching records.")}</p></div>'
 if p=='now':
  items=sorted([(c,r) for c in S for r in S[c] if date(r).startswith('2026')],key=lambda item:date(item[1]),reverse=True)[:12]
  return h+games(l)+f'<section class="group" style="margin-top:30px"><div class="group-title"><h2>{tr(l,"2026年の活動","2026 activities")}</h2></div><div class="records">'+''.join(record(l,c,r,True) for c,r in items)+'</div></section>'
 if p=='support':return h+f'<section class="support-panel"><h2>{tr(l,"支援","Support")}</h2><p>{tr(l,"ゲーム開発支援ページの仮置きです。","Temporary support page for game development.")}</p><button class="btn" disabled>{tr(l,"準備中","Coming soon")}</button></section>'
 return h

