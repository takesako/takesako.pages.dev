(()=>{const r=document.documentElement;let a='system';try{a=localStorage.getItem('takesako-appearance')||'system'}catch{}if(!['system','light','dark'].includes(a))a='system';r.dataset.appearance=a;r.dataset.theme=a==='system'?(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light'):a})();

try{document.documentElement.dataset.wallpaper=localStorage.getItem('takesako-wallpaper')||'grid'}catch{}
