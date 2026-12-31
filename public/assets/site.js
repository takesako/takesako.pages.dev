(()=>{
const root=document.documentElement;
function save(k,v){try{localStorage.setItem(k,v)}catch{}}
function theme(v){root.dataset.appearance=v;root.dataset.theme=v==='system'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):v;document.querySelectorAll('[data-theme-picker]').forEach(el=>el.value=v)}
theme(root.dataset.appearance||'system');matchMedia('(prefers-color-scheme: dark)').addEventListener('change',()=>{if(root.dataset.appearance==='system')theme('system')});
document.addEventListener('change',e=>{if(e.target.matches('[data-theme-picker]')){theme(e.target.value);save('takesako-appearance',e.target.value)}});
document.addEventListener('click',e=>{const a=e.target.closest('[data-lang-link],[data-choose-lang]');if(a)save('takesako-lang',a.dataset.langLink||a.dataset.chooseLang)});
// Remember the current explicit locale on actual localized pages, not on neutral URLs.
if(!document.body.dataset.preview&& !document.querySelector('[data-gateway]') && /^\/(ja|en)\//.test(location.pathname)) save('takesako-lang',root.lang);
function filter(container){const category=container.querySelector('[data-category-select]'),year=container.querySelector('[data-year-select]'),groups=[...container.querySelectorAll('[data-group]')],records=[...container.querySelectorAll('[data-record]')],count=container.querySelector('[data-count]'),empty=container.querySelector('[data-no-results]');const run=()=>{const c=category?.value||'',y=year?.value||'';let n=0;records.forEach(r=>{r.hidden=!!((c&&r.dataset.category!==c)||(y&&r.dataset.year!==y));if(!r.hidden)n++});groups.forEach(g=>g.hidden=!g.querySelector('[data-record]:not([hidden])'));if(count)count.textContent=String(n);if(empty)empty.hidden=n!==0};[category,year].forEach(el=>{el?.addEventListener('input',run);el?.addEventListener('change',run)});run()}
document.querySelectorAll('[data-filter-root]').forEach(filter);
if(document.body.dataset.preview==='true'){
 const shells=[...document.querySelectorAll('[data-preview-shell]')];
 function route(){const parts=(location.hash.slice(1)||'ja/home').split('/');const lang=parts.shift()==='en'?'en':'ja';let p=parts.join('/')||'home';const active=shells.find(s=>s.dataset.previewShell===lang);const pages=[...active.querySelectorAll('[data-preview-page]')];if(!pages.some(el=>el.dataset.previewPage===p))p='home';shells.forEach(s=>s.hidden=s!==active);root.lang=lang;active.querySelectorAll("[data-window-title]").forEach(title=>title.hidden=title.dataset.windowTitle!==p);pages.forEach(el=>el.hidden=el.dataset.previewPage!==p);active.querySelectorAll('[data-page-link]').forEach(a=>{if(a.dataset.pageLink===p.split('/')[0])a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});active.querySelectorAll('[data-lang-link]').forEach(a=>a.href='#'+a.dataset.langLink+'/'+p);document.title=pages.find(el=>!el.hidden).dataset.title;active.querySelector('.viewport').scrollTop=0;window.scrollTo(0,0)}
 window.addEventListener('hashchange',route);route();
}
})();

{
 const clocks=[...document.querySelectorAll('.clock')];
 function tick(){
  const now=new Date();
  for(const el of clocks){
   el.dateTime=now.toISOString();
   el.textContent=now.toLocaleString(el.lang==='ja'?'ja-JP':'en-US',{month:'short',day:'numeric',weekday:'short',hour:'2-digit',minute:'2-digit',hourCycle:'h23'});
  }
  setTimeout(tick,60000-Date.now()%60000);
 }
 if(clocks.length) tick();
}

(()=>{const root=document.documentElement;let saved;try{saved=localStorage.getItem('takesako-wallpaper')}catch{};function apply(value){root.dataset.wallpaper=value;document.querySelectorAll('[data-wallpaper]').forEach(el=>el.value=value)}apply(saved||'grid');document.addEventListener('change',e=>{if(e.target.matches('[data-wallpaper]')){apply(e.target.value);try{localStorage.setItem('takesako-wallpaper',e.target.value)}catch{}}})})();

for (const shell of document.querySelectorAll('.site-shell')) {
  const frame = shell.querySelector('.frame');
  const rail = frame.querySelector('.rail');
  const launchers = shell.querySelector('.launchers');
  const resume = shell.querySelector('.resume');
  const [closeButton, minimizeButton, zoomButton] = rail.querySelectorAll('button');

  function reveal() {
    frame.hidden = false;
    resume.hidden = launchers.hidden = true;
  }

  function hide(minimize) {
    frame.hidden = true;
    resume.hidden = !minimize;
    launchers.hidden = minimize;
    (minimize ? resume : launchers.firstElementChild).focus();
  }

  function zoom() {
    zoomButton.setAttribute('aria-pressed', String(frame.classList.toggle('large')));
  }

  rail.hidden = false;
  closeButton.onclick = () => hide(false);
  minimizeButton.onclick = () => hide(true);
  zoomButton.onclick = zoom;
  rail.ondblclick = event => {
    if (event.target === rail) zoom();
  };
  resume.onclick = () => {
    reveal();
    minimizeButton.focus();
  };
  shell.addEventListener('click', event => {
    if (event.target.closest('a[href]')) reveal();
  });
  window.addEventListener('hashchange', reveal);
  window.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !shell.hidden) {
      reveal();
      if (frame.classList.contains('large')) zoom();
    }
  });
}
