/* חלוניות מקור: ספריא וויקיפדיה נפתחות במקום, מתחת לפסקה. קישורים אחרים נפתחים בכרטיסייה חדשה ומסומנים ב-↗.
   שימוש: <script src="../assets/panels.js" data-root="#iyun"></script>  (data-root = אזור הדף שבו פועלים) */
(()=>{
const me=document.currentScript;const ROOT=(me&&me.dataset.root)||'main';
const css=`
a.sf,a.wk{cursor:pointer}
a.sf::after{content:"";display:inline-block;width:.42em;height:.42em;margin-inline-start:.25em;border-radius:50%;background:var(--mut);vertical-align:.18em;opacity:.7}
a.wk{text-decoration-style:dotted}
a.ext::after{content:"↗";font-size:.72em;margin-inline-start:.2em;color:var(--mut);vertical-align:.15em}
.sbx{margin:6px 0 20px;padding:16px 18px 6px;background:var(--card,var(--soft));border-radius:16px;box-shadow:0 1px 0 var(--line),0 8px 28px -18px rgba(0,0,0,.35);max-height:62vh;overflow:auto;animation:sbx .18s ease-out;text-align:right}
@keyframes sbx{from{opacity:0;transform:translateY(-4px)}}
@media (prefers-reduced-motion:reduce){.sbx{animation:none}}
.sbx .h{position:sticky;top:-16px;background:var(--card,var(--soft));display:flex;justify-content:space-between;align-items:center;gap:10px;font:500 14px/1.4 FRL,serif;color:var(--mut);margin:-16px -18px 10px;padding:12px 18px}
.sbx .x{all:unset;cursor:pointer;width:32px;height:32px;display:grid;place-items:center;border-radius:50%;background:var(--bg);color:var(--ink)}
.sbx p{margin:0 0 10px;font:19px/1.85 SH,serif}
.sbx.wkx p{font:17px/1.75 FRL,serif}
.sbx p.ft{font:14px/1.4 FRL,serif;margin:4px 0 12px;color:var(--mut)}
.sbx p.ft a{color:var(--ink)}`;
const st=document.createElement('style');st.textContent=css;document.head.append(st);

const live=location.protocol.startsWith('http')&&!/claude\.ai|claudeusercontent/.test(location.hostname);
const closeAll=()=>{document.querySelectorAll('.sbx').forEach(b=>b.remove());document.querySelectorAll('a.sf[aria-expanded=true],a.wk[aria-expanded=true]').forEach(x=>x.setAttribute('aria-expanded','false'))};
function open(a,title,load,full,fullText,cls){
  const host=a.closest('p,li,td,blockquote,dd')||a.parentElement;
  const anchor=host.closest('table')?(host.closest('.tw')||host.closest('table')):host;
  const old=anchor.nextElementSibling;const same=old&&old.classList.contains('sbx')&&old.dataset.u===a.href;
  closeAll();if(same)return;
  const box=document.createElement('div');box.className='sbx '+cls;box.dataset.u=a.href;box.setAttribute('role','region');
  const h=document.createElement('div');h.className='h';
  const t=document.createElement('span');t.textContent=title+' · טוען...';
  const x=document.createElement('button');x.className='x';x.textContent='✕';x.setAttribute('aria-label','סגור');
  x.onclick=()=>{box.remove();a.setAttribute('aria-expanded','false');a.focus()};
  h.append(t,x);box.append(h);anchor.after(box);a.setAttribute('aria-expanded','true');
  const foot=()=>{const l=document.createElement('a');l.href=full;l.target='_blank';l.rel='noopener';l.textContent=fullText;const f=document.createElement('p');f.className='ft';f.append(l);box.append(f)};
  load(box,t).then(u=>{if(u)full=u;foot()}).catch(()=>{t.textContent=title+' · לא נטען כאן';foot()});
}
const para=(box,s,c)=>{const q=document.createElement('p');if(c)q.className=c;q.textContent=String(s).replace(/\s+/g,' ').trim();box.append(q)};

/* קישור לספר שלם (בלי פרק או סעיף) נפתח בכרטיסייה רגילה */
/* הפניות כלליות (דף, פרק, סימן) מצומצמות לקטע של הסוגיה */
const NARROW={'Berakhot.29a':'Berakhot.29a.13-22','Mishneh_Torah,_Prayer_and_the_Priestly_Blessing.2':'Mishneh_Torah,_Prayer_and_the_Priestly_Blessing.2.2-4',
 'Shulchan_Arukh,_Orach_Chayim.110':'Shulchan_Arukh,_Orach_Chayim.110.1-2','Mishnah_Berurah.110':'Mishnah_Berurah.110.1-13',
 'Arukh_HaShulchan,_Orach_Chaim.110':'Arukh_HaShulchan,_Orach_Chaim.110.1-6'};
const narrow=a=>{const u=new URL(a.href);const r=decodeURIComponent(u.pathname.slice(1));
 let n=NARROW[r];if(!n&&/תפילה ב, ב-ד/.test(a.textContent)&&r.endsWith('Blessing.2.2'))n=r+'-4';
 if(!n&&/קי, א-ז/.test(a.textContent)&&r==='Mishnah_Berurah.110.1')n='Mishnah_Berurah.110.1-7';
 if(n){u.pathname='/'+n;a.href=u.toString()}};
function sefaria(a){
  const ref=decodeURIComponent(new URL(a.href).pathname.slice(1));
  open(a,a.textContent,async(box,t)=>{
    const r=await fetch('https://www.sefaria.org/api/v3/texts/'+encodeURIComponent(ref)+'?version=hebrew&return_format=text_only');
    const d=await r.json();const v=(d.versions||[])[0];
    const flat=y=>Array.isArray(y)?y.flatMap(flat):[y];
    const parts=v?flat(v.text).filter(Boolean):[];if(!parts.length)throw 0;
    t.textContent=d.heRef||a.textContent;parts.forEach(p=>para(box,p));
    if(v.versionTitle)para(box,'מהדורה: '+v.versionTitle,'ft');
  },a.href,'לפתוח בספריא','');
}
function wiki(a){
  const title=a.dataset.wt||decodeURIComponent(new URL(a.href).pathname.replace(/^\/wiki\//,'')).replace(/_/g,' ');
  const key=encodeURIComponent(title.replace(/ /g,'_'));
  open(a,title,async(box,t)=>{
    const r=await fetch('https://he.wikipedia.org/api/rest_v1/page/summary/'+key+'?redirect=true');if(!r.ok)throw 0;
    const d=await r.json();if(!d.extract)throw 0;
    t.textContent=d.title||title;d.extract.split(/\n+/).filter(Boolean).forEach(p=>para(box,p));
    return d.content_urls&&d.content_urls.desktop&&d.content_urls.desktop.page;
  },'https://he.wikipedia.org/wiki/'+key,'לערך המלא בוויקיפדיה','wkx');
}
document.querySelectorAll(ROOT+' a[href^="http"]').forEach(a=>{
  const u=new URL(a.href);
  if(/(^|\.)sefaria\.org(\.il)?$/.test(u.hostname)&&/[0-9,]/.test(decodeURIComponent(u.pathname))&&!u.pathname.startsWith('/api')){narrow(a);a.classList.add('sf');a.setAttribute('aria-expanded','false');if(live)a.addEventListener('click',e=>{e.preventDefault();sefaria(a)})}
  else if(u.hostname==='he.wikipedia.org'&&(u.pathname.startsWith('/wiki/')||a.dataset.wt)){a.classList.add('wk');a.setAttribute('aria-expanded','false');if(live)a.addEventListener('click',e=>{e.preventDefault();wiki(a)})}
  else{a.classList.add('ext');a.target='_blank';a.rel='noopener'}
});
})();
