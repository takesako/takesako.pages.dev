"""Build the localized static portfolio. Python 3.12+; no network needed."""
from pathlib import Path
import hashlib
import content as c
import policies
import json, os, html, re, base64, mimetypes, shutil
from xml.sax.saxutils import escape
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parent
PUBLIC=ROOT/'public'
BASE=os.environ.get('SITE_URL','https://takesako.pages.dev').rstrip('/')
LANGS=('ja','en')
# Keep the canonical slugs stable, even when display names change.
RETIRED=('chronicle','now')
PAGES={key:value for key,value in c.PAGES.items() if key not in RETIRED}
PAGES.update({'arcade':('ゲーム','Arcade','gamepad'),'lab':('開発','Development','lab'),'library':('業績','Publications','book'),'about':('プロフィール','About','user')})
SLUGS={'hexagon-3d':'hexagon3d','tanpo-pops':'tanpopops','ten-chi-ku':'tenchiku'}
# UI translations added separately; publication titles retain their original language when no translation is supplied.
GAME_EN={'hexagon-3d':('Hexagon 3D','A 3D rhythm action game.'),'tanpo-pops':('TANPO POPS','A rhythm game about placing edible chrysanthemums on sashimi.'),'ten-chi-ku':('TEN・CHI・KU','A game for experiencing gagaku, Japanese court music.')}
GAMES={SLUGS[g['id']]:g for g in c.P['games'] if g['id'] in SLUGS}
for slug,g in GAMES.items():
 title= c.val(g['title'],'ja'); en,desc=GAME_EN[g['id']]
 PAGES['arcade/'+slug]=(title,en,'gamepad')
PAGES["arcade/tenchiku"]=("天地空（てんちくう）| 雅楽事始め","TEN・CHI・KU | An Introduction to Gagaku","gamepad")
MENU=[key for key in c.PAGES if key not in (*RETIRED, 'support')]+['support']
PAGES['support']=('応援する','Support','heart')
PAGES.update({slug: (*labels, "book") for slug, labels in policies.LABELS.items()})
c.PAGES=PAGES
c.name=lambda l,p:PAGES[p][0 if l=='ja' else 1]

def path(l,p):return '/'+(l+'/' if l else '')+('' if p=='home' else p+'/')
def href(l,p,preview=False):return '#'+l+'/'+p if preview else path(l,p)
c.href=href

def tr(l,ja,en):return ja if l=='ja' else en
def e(s):return html.escape(str(s),quote=True)
def name(l,p):return c.name(l,p)
def icon(n):return c.icon(n)
def game_title(l,g):return c.val(g['title'],'ja') if l=='ja' else GAME_EN[g['id']][0]
def game_desc(l,g):return c.val(g['description'],'ja') if l=='ja' else GAME_EN[g['id']][1]
def game_image(g):return '/assets/games/'+{'hexagon-3d':'hexagon3d-social.png','tanpo-pops':'tanpo-pops-facebook.jpg','ten-chi-ku':'tenchiku-social.jpg'}[g['id']]
def game_art(g,l):return f'<img src="{game_image(g)}" alt="" width="1200" height="630" decoding="async">'
def games(l,preview=False,heading=True,play_to_detail=False):
 cards=[]
 for slug,g in GAMES.items():
  detail=href(l,'arcade/'+slug,preview)
  title=e(game_title(l,g)); desc=e(game_desc(l,g))
  link=c.ext(g['url'],tr(l,'遊ぶ','Play')) if c.safeurl(g.get('url')) else f'<span class="status">{tr(l,"開発中","In development")}</span>'
  if play_to_detail:link=f'<a href="{detail}">{tr(l,"遊ぶ","Play")}</a>'
  cards.append(f'<article class="game-card"><a class="game-art" href="{detail}" aria-label="{title}">{game_art(g,l)}</a><div class="game-info"><h3><a href="{detail}">{title}</a></h3><p>{desc}</p><div class="game-foot"><span class="date">{e(g.get("year",""))}</span>{link}</div></div></article>')
 return '<section class="home-section">'+(f'<div class="section-head"><h2><a href="{href(l,"arcade",preview)}">{name(l,"arcade")}</a></h2></div>' if heading else '')+'<div class="games">'+''.join(cards)+'</div></section>'

def recent(l):
 items=sorted([(k,r) for k in c.S for r in c.S[k] if c.date(r).startswith('2026')],key=lambda item:c.date(item[1]),reverse=True)[:12]
 return f'<section class="group"><div class="group-title"><h2>{tr(l,"最近の活動","Recent activity")}</h2></div><div class="records">'+''.join(c.record(l,k,r,True) for k,r in items)+'</div></section>'

def home(l,preview):
 title=tr(l,'竹迫 良範','Yoshinori TAKESAKO')
 aff=tr(l,'徳島県神山町に移住し高専でプログラミングを教えています。','I moved to Kamiyama, Tokushima, where I teach programming at Kamiyama Marugoto College.')
 hero=f'<section class="hero"><div><h1>{title}</h1><p>{aff}</p><div class="hero-links">{c.ext("https://github.com/takesako","GitHub")}{c.ext(c.P["source"]["url"],"researchmap")}{c.ext("https://x.com/takesako","X (@takesako)")}</div></div></section>'
 tiles=''.join(f'<a class="shortcut" href="{href(l,p,preview)}">{icon(PAGES[p][2])}<strong>{name(l,p)}</strong>{icon("arrow")}</a>' for p in ('lab','library','classroom','about','support'))
 return hero+games(l,preview,play_to_detail=True)+recent(l)+f'<section class="home-section"><div class="shortcuts">{tiles}</div></section>'

def content(l,p,preview=False):
 if p in policies.LABELS:return policies.render(l,p)
 if p=='home':return home(l,preview)
 h=f'<header class="page-heading"><h1>{e(name(l,p))}</h1></header>'
 if p=='arcade':return h+games(l,preview,False)+support_link(l,preview)
 if p=='arcade/tanpopops':
  subtitle=tr(l,'刺身の上に タンポポを','Put a Dandelion on the Sashimi')
  tagline=tr(l,'刺身をなぞって、自分だけの音楽を作ろう。','Trace the sashimi and make music of your own.')
  description=tr(l, (
   '次々と流れてくる刺身のトレイをなぞって、指を離す。ビートに合わせてタンポポがのり、ひとつひとつの作業が音楽に変わっていく、新感覚のリズムゲームです。',
   '始まりはシンプルなバスドラム。作業の効率が上がるほど、音が重なり、リズムが変化し、あなただけのダンスミュージックが生まれます。',
   'テクノ、ハウス、トランス、ドラムンベースなど、14種類の音楽ジャンルを収録。工場を強化しながら全国32の港を巡り、各地の名産品をモチーフにした海鮮ボスに挑みましょう。',
   '仕事に夢中になっているうちに、いつの間にか自分が音楽を奏でている。そんな体験を目指して制作しました。',
  ), (
   'Trace the trays of sashimi as they pass by, then lift your finger. Dandelions land on the beat, turning each task into part of the music in this rhythm game.',
   'It starts with a simple kick drum. As you get more efficient, sounds layer up and rhythms change until you’re making your own dance music.',
   'Explore 14 genres, including techno, house, trance, and drum and bass. Upgrade your factory, visit 32 ports across Japan, and take on seafood bosses inspired by local specialties.',
   'I wanted to capture the moment when you’re so absorbed in the work that you suddenly realize you’re playing music.',
  ))
  paragraphs=''.join(f'<p>{e(line)}</p>' for line in description)
  availability=tr(l,'期間限定・ブラウザ版無料公開中','Free to play in your browser for a limited time')
  devices=tr(l,'PC・スマートフォン・タブレット対応｜インストール不要','Play on PC, smartphone, or tablet. No installation required.')
  play=c.ext('https://tanpopops.takesako.com/',tr(l,'▶ 今すぐ遊ぶ','▶ Play now'))
  support=tr(l,'♥ 応援する','♥ Support')
  return f"""<div class="breadcrumbs"><a href="{href(l,'arcade',preview)}">{name(l,'arcade')}</a></div>{h}
   <article>
    <h2>{subtitle}</h2>
    <div class="game-art">{game_art(GAMES["tanpopops"],l)}</div>
    <p><strong>{tagline}</strong></p>{paragraphs}
    <p><strong>{availability}</strong></p><p>{devices}</p>
    <div class="hero-links">{play}<a href="{href(l,'support',preview)}">{support}</a></div>
   </article>"""
 if p=='arcade/hexagon3d':
  game=GAMES['hexagon3d']
  lead=tr(l,'150 BPMのビートに乗って、回転するコースの全10セクターを進む3Dリズムアクション。','A 3D rhythm-action game where you navigate all 10 sectors of a rotating course to a 150 BPM beat.')
  course=tr(l,'三角形から六角形へ、コースの形が変化するたびに、壁の配置や抜け道の見え方も変わります。','From triangles to hexagons, each change in the shape of the course gives you a new set of walls and gaps to read.')
  rhythm=tr(l,'ビートを聴きながら次の抜け道を見つけ、タイミングを合わせて壁をかわしましょう。リズムをつかむほど、回転するコースの先を読みやすくなります。','Listen to the beat, spot the next opening, and time your move to slip past the wall. Once you find the rhythm, it gets easier to read what’s coming around the course.')
  play=c.ext(game['url'],tr(l,'▶ 今すぐ遊ぶ','▶ Play now'))
  support=tr(l,'♥ 応援する','♥ Support')
  return f"""<div class="breadcrumbs"><a href="{href(l,'arcade',preview)}">{name(l,'arcade')}</a></div>{h}
   <article>
    <div class="game-art">{game_art(game,l)}</div>
    <p><strong>{lead}</strong></p><p>{course}</p><p>{rhythm}</p>
    <div class="hero-links">{play}<a href="{href(l,'support',preview)}">{support}</a></div>
   </article>"""
 if p=='arcade/tenchiku':
  story_file=ROOT/'source'/tr(l,'tenchiku.md','tenchiku.en.md')
  story=''.join(f'<p>{e(paragraph)}</p>' for paragraph in story_file.read_text(encoding='utf-8').strip().split('\n\n'))
  play=c.ext('https://tenchiku.takesako.com/',tr(l,'▶ 今すぐ遊ぶ','▶ Play now'))
  support=tr(l,'♥ 応援する','♥ Support')
  captions=tr(l,[
   '天地空（てんちくう）八つの楽器を選択','龍笛（りゅうてき）夜空を舞う龍と回し',
   '篳篥（ひちりき）山々を飛び越える舞人','笙（しょう）鳳凰と奏する天上の和音',
   '楽箏（がくそう）十三本の絃をなぞる','楽琵琶（がくびわ）右手だけで掻撥に挑戦',
   '三鼓（さんこ）鞨鼓の高速連打に挑戦','一緒に合奏　八つの楽器が響き合う'],[
   'TEN・CHI・KU · Choose from eight instruments','Ryūteki · Follow the dragon through a melodic turn in the night sky',
   'Hichiriki · A dancer leaps over the mountains','Shō · Play heavenly chords with a phoenix',
   'Gaku-sō · Trace the thirteen strings','Gaku-biwa · Sweep the strings with just your right hand',
   'Percussion · Try a rapid roll on the kakko','Ensemble · Hear all eight instruments together'])
  gallery='<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,22rem),1fr));gap:1.4rem 1rem">'
  for i,caption in enumerate(captions,1):
   src=f'/assets/games/tenchiku/{i:02}.webp'
   if preview:src='data:image/webp;base64,'+base64.b64encode((PUBLIC/src[1:]).read_bytes()).decode()
   gallery+=f'<figure style="margin:0"><a href="{src}" target="_blank" rel="noopener"><img src="{src}" width="1600" height="900" loading="lazy" decoding="async" alt="{e(caption)}" style="display:block;width:100%;height:auto;border-radius:12px"></a><figcaption style="padding-top:.5em;font-size:.92em">{e(caption)}</figcaption></figure>'
  gallery+='</div>'
  url='https://tenchiku.takesako.com/'
  actions=f'<div class="hero-links" style="display:flex;flex-wrap:wrap;gap:.6em">{play}<a href="{href(l,"support",preview)}">{support}</a></div><p style="overflow-wrap:anywhere"><a href="{url}" target="_blank" rel="noopener noreferrer">{url}</a></p>'
  video_title=tr(l,'ゲーム紹介動画','Game trailer')
  media=f"""<section><h2>{video_title}</h2>
   <iframe title="{video_title}" src="https://www.youtube-nocookie.com/embed/s87zEfkyb1A" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" allow="encrypted-media; picture-in-picture; fullscreen" allowfullscreen style="display:block;width:100%;max-width:960px;aspect-ratio:16/9;height:auto;border:0;border-radius:12px"></iframe>
   <p><a href="https://www.youtube.com/watch?v=s87zEfkyb1A" target="_blank" rel="noopener noreferrer">{tr(l,'YouTubeで見る','Watch on YouTube')}</a></p></section>
   <section><h2>{tr(l,'掲載先','Where to find the game')}</h2>
   <ul style="overflow-wrap:anywhere">
    <li>{tr(l,'フリーゲーム夢現','Freegame Mugen')} · <a href="https://freegame-mugen.jp/browser/game_17270.html" target="_blank" rel="noopener noreferrer">{tr(l,'天地空の作品ページ','Game listing')}</a></li>
    <li>X（@takesako） · <a href="https://x.com/takesako/status/2138667202132009187" target="_blank" rel="noopener noreferrer">{tr(l,'天地空の紹介投稿','Announcement post')}</a></li>
   </ul></section>"""
  article=(ROOT/'source'/f'tenchiku.{l}.html').read_text(encoding='utf-8').format(actions=actions,gallery=gallery,media=media,story=story)
  return f'<div class="breadcrumbs"><a href="{href(l,"arcade",preview)}">{name(l,"arcade")}</a></div>{h}<article>{article}</article>'
 if p.startswith('arcade/'):
  g=GAMES[p.split('/')[1]];play=c.ext(g['url'],tr(l,'ゲームを遊ぶ','Play game')) if c.safeurl(g.get('url')) else f'<span class="status">{tr(l,"開発中","In development")}</span>'
  return f'<div class="breadcrumbs"><a href="{href(l,"arcade",preview)}">{name(l,"arcade")}</a></div>'+h+f'<article class="game-detail"><div class="game-art">{game_art(g,l)}</div><p>{e(game_desc(l,g))}</p><div class="hero-links">{play}<a href="{href(l,"support",preview)}">{name(l,"support")}</a></div></article>'
 if p=='support':
  source = ROOT / 'source' / tr(l, 'support.md', 'support.en.md')
  story, appeal = source.read_text().strip().split('\n\n---\n\n')
  def paragraphs(section):
   return ''.join((f'<h2>{e(paragraph[3:])}</h2>' if paragraph.startswith('## ') else f'<p>{e(paragraph)}</p>') for paragraph in section.split('\n\n'))
  author = tr(l, '制作者', 'Created by')
  label = tr(l, 'Ko-fiで応援する', 'Buy me a coffee on Ko-fi')
  rhythm, gagaku = story.split('\n\n## ')
  covers = ''.join(
   f'<a href="{href(l,"arcade/"+slug,preview)}" aria-label="{e(game_title(l,GAMES[slug]))}">{game_art(GAMES[slug],l)}</a>'
   for slug in ('tenchiku', 'hexagon3d', 'tanpopops')
  )
  stories = ''.join(f'<section class="feature">{paragraphs(text)}</section>' for text in ('## '+gagaku, rhythm))
  signature = f'<p class="creator" style="display:flex;align-items:center;white-space:nowrap;gap:.4em">{author} <span class="site-logo" aria-hidden="true"></span><strong>takesako</strong></p>'
  button = f'<a class="kofi" href="https://ko-fi.com/J2Y52DFNG2" target="_blank" rel="noopener noreferrer"><img src="https://storage.ko-fi.com/cdn/kofi5.png?v=6" height="36" style="height:36px;width:auto;max-width:100%" alt="{label}"></a>'
  donations, feedback = appeal.split('\n\n## ', 1)
  form = tr(l, '感想・ご要望を送る', 'Send feedback')
  ofuse = tr(l, 'OFUSEで応援する', 'Support on OFUSE')
  return f"""<article class="support-story">{h}
   <section class="appeal">
    {paragraphs(donations)}
    <div class="hero-links" style="align-items:center">
     <a href="https://ofuse.me/takesako" target="_blank" rel="noopener noreferrer">{ofuse}{icon("arrow")}</a>
     {button}
    </div>
   </section>
   <div class="support-gallery"><div class="covers">{covers}</div></div>
   <div class="features">{stories}</div>
   <section class="support-feedback">
    {paragraphs('## '+feedback)}
    <div class="hero-links"><a href="https://forms.gle/6PHP7RGvxSw1pkhAA" target="_blank" rel="noopener noreferrer">{form}{icon("arrow")}</a></div>
   </section>
   {signature}
  </article>"""
 return c.content(l,p,preview)
def support_link(l,preview):return f'<a class="shortcut support-link" href="{href(l,"support",preview)}">{icon("heart")}<strong>{tr(l,"応援する","Support")}</strong>{icon("arrow")}</a>'

def topbar(l,p,preview=False):
 nav=''.join(f'<a href="{href(l,k,preview)}" data-page-link="{k}"'+(' aria-current="page"' if k==(p.split('/')[0]) else '')+f'>{e(tr(l,"開発","Development") if k=="lab" else tr(l,"経歴","About") if k=="about" else name(l,k))}</a>' for k in MENU)
 links=''.join(f'<a href="{href(a,p,preview)}" lang="{a}" hreflang="{a}" data-lang-link="{a}"'+(' aria-current="true"' if a==l else '')+f'>{a.upper()}</a>' for a in LANGS)
 return f'<header class="topbar"><a class="brand" href="{href(l,"home",preview)}" aria-label="{tr(l,"ホーム","Home")}"><span class="site-logo" aria-hidden="true"></span></a><nav class="menu" aria-label="{tr(l,"カテゴリ","Categories")}">{nav}</nav><div class="settings"><label class="theme-wrap"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" stroke="currentColor" stroke-width="1.4" fill="none"/><path d="M8 2a6 6 0 0 0 0 12Z" fill="currentColor"/></svg><select data-theme-picker aria-label="{tr(l,"外観","Appearance")}"><option value="system">{tr(l,"自動","Auto")}</option><option value="light">{tr(l,"ライト","Light")}</option><option value="dark">{tr(l,"ダーク","Dark")}</option></select></label><nav class="lang" aria-label="{tr(l,"言語","Language")}">{links}</nav><time class="clock" lang="{l}"></time></div></header>'

def policy_nav(l,preview=False,neutral=False):
 links=''.join(f'<a href="{href("" if neutral else l, key, preview)}">{name(l,key)}</a>' for key in policies.LABELS)
 return f'<nav class="policy-links" aria-label="{tr(l,"お問い合わせ・規約","Contact and policies")}">{links}</nav>'
def footer(l,preview=False):return f'<footer class="footer">{policy_nav(l,preview)}<span>© Yoshinori TAKESAKO</span><span>{c.ext("https://github.com/takesako","GitHub")} · {c.ext(c.P["source"]["url"],"researchmap")}</span></footer>'
def shell(l,p,preview=False):
 attrs=f' data-preview-shell="{l}"'+(' hidden' if l=='en' else '') if preview else ''
 pages=''
 window_titles=[]
 for k in PAGES if preview else [p]:
  pa=f' data-preview-page="{k}" data-title="{e(name(l,k))} | takesako"'+(' hidden' if k!='home' else '') if preview else ''
  body=content(l,k,preview)
  heading=re.search(r'<h1\b[^>]*>(.*?)</h1>',body)
  title=heading.group(1)
  body=body[:heading.start()]+body[heading.end():]
  body=body.replace('<header class="page-heading"></header>','')
  title_attrs=f' data-window-title="{k}"' if preview else ''
  invisible=' hidden' if preview and k!=p else ''
  window_titles.append(f'<h1 class="window-title"{title_attrs}{invisible}>{title}</h1>')
  if k not in policies.LABELS and k!='support':
   body=f'<div class="portfolio">{body}</div>'
  pages+=f'<div class="page"{pa}>{body}{footer(l,preview)}</div>'
 # One content tree; PNG is a single CSS background, only on large screens.
 labels=tr(l, ('閉じる','最小化','拡大・復元','ウィンドウを戻す'), ('Close','Minimize','Zoom or restore','Restore window'))
 controls=''.join(f'<button type="button" title="{label}" aria-label="{label}">{symbol}</button>' for label,symbol in zip(labels,'×−⤢'))
 shortcuts=''.join(f'<a href="{href(l,key,preview)}">{icon(PAGES[key][2])}{name(l,key)}</a>' for key in MENU if key!='home')
 return f"""<div class="site-shell"{attrs}><div class="desktop-stage"><div class="screen-canvas">
 {topbar(l,p,preview)}
 <div class="desk">
  <nav class="launchers" hidden>{shortcuts}</nav>
  <button class="resume" hidden><span class="site-logo"></span>{labels[3]}</button>
  <div class="frame">
   <div class="rail">{controls}{"".join(window_titles)}</div>
   <main class="viewport" id="main-{l}">{pages}</main>
  </div>
 </div></div></div></div>"""

DESC={'home':('竹迫良範のポートフォリオ。ゲーム、研究、開発、教育、業績。','Yoshinori Takesako’s portfolio: games, research, development, education and publications.'),'arcade':('竹迫良範の自作ゲーム一覧。','Independent games by Yoshinori Takesako.'),'lab':('竹迫良範の研究・開発・作品。','Research, development and projects by Yoshinori Takesako.'),'library':('竹迫良範の論文、書籍、講演、メディア掲載。','Papers, books, talks and media coverage by Yoshinori Takesako.'),'classroom':('竹迫良範の教育活動と担当授業。','Teaching and educational activities by Yoshinori Takesako.'),'chronicle':('竹迫良範の活動年表。','A timeline of Yoshinori Takesako’s activities.'),'now':('竹迫良範の最近の活動。','Recent activities by Yoshinori Takesako.'),'support':('個人ゲーム開発への任意支援。','Voluntary support for independent game development.'),'about':('竹迫良範のプロフィール、経歴、学歴、受賞。','Yoshinori Takesako’s profile, career, education and awards.')}
DESC.update(policies.LABELS)
def desc(l,p):return game_desc(l,GAMES[p.split('/')[1]]) if p.startswith('arcade/') else DESC[p][0 if l=='ja' else 1]
def alternates(p):return ''.join(f'<link rel="alternate" hreflang="{a}" href="{BASE}{path(a if a!="x-default" else "",p)}">' for a in ('ja','en','x-default'))
def metadata(l,p):
 localized=l in LANGS; title=(name(l,p)+' | takesako') if localized else ('takesako' if p=='home' else name('en',p)+' | takesako')
 description=desc(l if localized else 'en',p); url=BASE+path(l,p)
 return f'<title>{e(title)}</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{url}">{alternates(p)}<meta property="og:type" content="website"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/assets/images/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:locale" content="{"ja_JP" if l=="ja" else "en_US"}"><meta name="twitter:card" content="summary_large_image">'
def structured(l,p):
 person={'@type':'Person','@id':BASE+'/#person','name':'Yoshinori Takesako','alternateName':['竹迫 良範','takesako'],'url':BASE+'/','sameAs':['https://github.com/takesako',c.P['source']['url']]}
 data={'@context':'https://schema.org','@type':'WebPage','name':name(l,p),'url':BASE+path(l,p),'inLanguage':l,'description':desc(l,p)}
 if p in ('home','about'):data.update({'@type':'ProfilePage','mainEntity':person})
 if p.startswith('arcade/'):
  g=GAMES[p.split('/')[1]]; game={'@type':'VideoGame','name':game_title(l,g),'description':game_desc(l,g),'author':person,'image':BASE+game_image(g),'url':BASE+path(l,p)}
  if c.safeurl(g.get('url')):game['sameAs']=[g['url']]
  data['mainEntity']=game
 return '<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace('<','\\u003c')+'</script>'
STYLE=(PUBLIC/'assets/site.css').read_bytes()
STYLE_NAME='site-'+hashlib.sha256(STYLE).hexdigest()[:12]+'.css'
HEAD='<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/assets/brand/favicon.svg" type="image/svg+xml"><link rel="alternate icon" href="/assets/brand/favicon.ico"><link rel="stylesheet" href="/assets/'+STYLE_NAME+'"><script src="/assets/appearance.js"></script>'
def make(l,p):
 return f'<!doctype html><html lang="{l}"><head>{HEAD}{metadata(l,p)}{structured(l,p)}</head><body>{shell(l,p)}<script src="/assets/site.js?v=9" defer></script></body></html>'
def gateway(p):
 title='takesako' if p=='home' else e(name('en',p))
 links=''.join(f'<a class="gateway-link" href="{path(l,p)}" data-choose-lang="{l}" lang="{l}" hreflang="{l}"><strong>{"日本語" if l=="ja" else "English"}</strong><span>{e(name(l,p))}</span>{icon("arrow")}</a>' for l in LANGS)
 return f'<!doctype html><html lang="en"><head>{HEAD}{metadata("",p)}</head><body><main class="gateway" data-gateway><span class="site-logo" aria-hidden="true"></span><h1>{title}</h1><div class="gateway-links">{links}</div>{policy_nav("en",neutral=True)}</main><script src="/assets/site.js?v=9" defer></script><script src="/assets/locale.js" defer></script></body></html>'
def write_page(url,doc):
 dest=PUBLIC/url.lstrip('/')/'index.html';dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(doc,encoding='utf-8')

def build_preview():
 # Offline preview only: embed each shared asset once in CSS variables. Production uses normal files.
 css=(PUBLIC/'assets/site.css').read_text(); script=(PUBLIC/'assets/site.js').read_text(); appearance=(PUBLIC/'assets/appearance.js').read_text();
 raw=''.join(shell(l,'home',True) for l in LANGS)
 # Replace image tags with shared CSS-backed previews; avoid base64 copies per card.
 assets={}
 def uri(s):
  f=PUBLIC/s.lstrip('/');return 'data:'+mimetypes.guess_type(f)[0]+';base64,'+base64.b64encode(f.read_bytes()).decode()
 for g in GAMES.values():
  a=game_image(g); ident=g['id']; raw=raw.replace(f'<img src="{a}" alt="" width="1200" height="630" decoding="async">',f'<span class="preview-game-art art-{ident}" aria-hidden="true"></span>');assets[ident]=uri(a)
 for a in ['/assets/images/macbook-frame.png','/assets/brand/logo.svg']:
  css=css.replace(a,uri(a))
 css+='\n.preview-game-art{display:block;width:100%;height:100%;background-size:cover;background-position:center;}'+''.join(f'.art-{k}{{background-image:url("{v}")}}' for k,v in assets.items())
 preview='<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>takesako</title><script>'+appearance+'</script><style>'+css+'</style></head><body data-preview="true">'+raw+'<script>'+script+'</script></body></html>'
 (ROOT/'preview.html').write_text(preview,encoding='utf-8')

if __name__=='__main__':
 (PUBLIC/'assets'/STYLE_NAME).write_bytes(STYLE)
 for l in LANGS:
  for p in PAGES:write_page(path(l,p),make(l,p))
 for p in PAGES:write_page(path('',p),gateway(p))
 urls=[BASE+path(l,p) for p in PAGES for l in ('','ja','en')]
 (PUBLIC/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{escape(u)}</loc></url>\n' for u in urls)+'</urlset>\n')
 (PUBLIC/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
 (PUBLIC/'_headers').write_text('/assets/*\n  Cache-Control: public, max-age=86400\n/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
 redirects=[]
 for l in ('', *LANGS):
  for slug in RETIRED:
   old=path(l,slug)
   (PUBLIC/old.strip('/')/'index.html').unlink(missing_ok=True)
   for alias in (old, old.rstrip('/'), old.rstrip('/')+'.html'):
    redirects.append(f'{alias} {path(l,"home")} 301')
 for l in LANGS:
  for p in MENU:
   if p!='home':redirects.append(f'/{l}/{p}.html /{l}/{p}/ 301')
 (PUBLIC/'_redirects').write_text('\n'.join(redirects)+'\n')
 (PUBLIC/'404.html').write_text(f'<!doctype html><html lang="en"><head>{HEAD}<title>404 | takesako</title></head><body><main class="gateway"><h1>404</h1><a href="/ja/">日本語</a> / <a href="/en/">English</a>{policy_nav("en",neutral=True)}</main></body></html>')
 build_preview()
 print(f'{len(PAGES)*2} localized pages, {len(PAGES)} language selectors; {sum(map(len,c.S.values()))} source records.')
