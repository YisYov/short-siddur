# בונה את havinenu/iyun/index.html מתוך docs/havinenu-iyun.md
# הרצה: python3 tools/build_iyun.py
import re, markdown
from bs4 import BeautifulSoup
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
md = (ROOT / 'docs/havinenu-iyun.md').read_text(encoding='utf-8')
md = re.sub(r'^# .*\n', '', md, count=1)          # הכותרת הראשית נבנית בנפרד
html = markdown.markdown(md, extensions=['tables', 'sane_lists'])
soup = BeautifulSoup(html, 'html.parser')

HEB = 'אבגדהוזחטיכלמנסעפצקרשת'
def heb(n):
    if n <= 10: return HEB[n-1]
    t = ['', 'י', 'כ'][n // 10] if n < 30 else ''
    u = n % 10
    if n == 15: return 'טו'
    if n == 16: return 'טז'
    return t + (HEB[u-1] if u else '')

# קישורים חיצוניים בכרטיסייה חדשה
for a in soup.find_all('a'):
    if a.get('href', '').startswith('http'):
        a['target'] = '_blank'; a['rel'] = 'noopener'

# פרקים: כל h2 פותח section
sections, toc = [], []
cur = None
for el in list(soup.contents):
    if getattr(el, 'name', None) == 'h2':
        n = len(sections) + 1
        sid = f's{n}'
        sec = soup.new_tag('section', id=sid, **{'class': 'ch'})
        num = soup.new_tag('span', **{'class': 'num'}); num.string = heb(n)
        h = soup.new_tag('h2'); h.append(num)
        t = soup.new_tag('span', **{'class': 'ht'}); t.string = el.get_text(); h.append(t)
        sec.append(h)
        toc.append((sid, heb(n), el.get_text()))
        sections.append(sec); cur = sec
        el.extract()
    elif cur is not None:
        cur.append(el.extract())
    else:
        el.extract()  # לפני הפרק הראשון אין תוכן

def sec_by(title_part):
    for s in sections:
        if title_part in s.h2.get_text(): return s

# מקור מרכזי: הטקסט של מהרי"ץ בגופן הסידור
s = sec_by('פעולת צדיק')
if s:
    s['class'] = ['ch', 'feature']
    h3 = s.find('h3')
    if h3:
        box = soup.new_tag('div', **{'class': 'srcbox'})
        h3.insert_before(box)
        for el in list(h3.find_all_next()):
            if el.parent is s or el is h3:
                pass
        nodes = []
        nxt = h3
        while nxt is not None:
            nodes.append(nxt); nxt = nxt.find_next_sibling()
        for n_ in nodes: box.append(n_.extract())
        for p in box.find_all('p'):
            if p.get_text().startswith('['): p['class'] = ['ed']
            elif not p.find('strong'): p['class'] = ['q']

# קומרנא: הטקסט המלא בתוך details
s = sec_by('הקומרנא')
if s:
    for li in s.find_all('li'):
        if 'הטקסט המלא' in li.get_text()[:30]:
            d = soup.new_tag('details', **{'class': 'full'})
            sm = soup.new_tag('summary'); sm.string = 'לטקסט המלא של שלחן הטהור, סעיף א וזר זהב'
            d.append(sm)
            inner = soup.new_tag('div', **{'class': 'srcbox'})
            kids = list(li.contents)
            for k in kids[1:]: inner.append(k.extract())
            for p in inner.find_all('p'):
                if not p.find('strong'): p['class'] = ['q']
            d.append(inner)
            ul = li.parent
            ul.insert_after(d)
            li.extract()
            if not ul.find('li'): ul.extract()
            break

# סוף דבר
s = sec_by('סוף דבר')
if s: s['class'] = ['ch', 'coda']

# טבלאות בתוך עוטף לגלילה
for t in soup.find_all('table'):
    w = soup.new_tag('div', **{'class': 'tw'}); t.wrap(w)


# קישורים לוויקיפדיה: הופעה ראשונה בדף בלבד, לא בכותרות, לא בתוך קישור ולא בציטוט מקור
WIKI = [
 (r'רי"ף', 'רי"ף'), (r'רמב"ם', 'רמב"ם'), (r'רא"ש', 'רבנו אשר בן יחיאל'),
 (r'שולחן ערוך', 'שולחן ערוך'), (r'בית יוסף', 'בית יוסף (ספר)'), (r'כסף משנה', 'כסף משנה'),
 (r'משנה ברורה', 'משנה ברורה'), (r'ביאור הלכה', 'ביאור הלכה'), (r'מגן אברהם', 'מגן אברהם'),
 (r'חיי אדם', 'חיי אדם'), (r'ערוך השולחן', 'ערוך השולחן'), (r'כף החיים', 'כף החיים'),
 (r'ילקוט יוסף', 'ילקוט יוסף'), (r'פרי מגדים', 'פרי מגדים'), (r'מאירי', 'מנחם המאירי'),
 (r'אור זרוע', 'אור זרוע'), (r'רבי עקיבא איגר|רע"א', 'עקיבא איגר'), (r'ט"ז', 'טורי זהב'),
 (r'תוספות', 'בעלי התוספות'), (r'רש"י', 'רש"י'), (r'רבן גמליאל', 'רבן גמליאל דיבנה'),
 (r'רבי יהושע', 'רבי יהושע בן חנניה'), (r'רבי עקיבא(?! איגר)', 'רבי עקיבא'), (r'אביי', 'אביי'),
 (r'הטור|ארבעה טורים', 'ארבעה טורים'), (r'תלמוד הבבלי|הבבלי', 'תלמוד בבלי'), (r'תלמוד הירושלמי|הירושלמי', 'תלמוד ירושלמי'),
 (r'גניזת קהיר', 'גניזת קהיר'), (r'נוסח ארץ ישראל', 'נוסח ארץ ישראל'), (r'הרבנות הצבאית', 'הרבנות הצבאית'),
 (r'שלחן הטהור', 'שולחן הטהור'),
]
from urllib.parse import quote
from bs4 import NavigableString
L = r'[\u05d0-\u05ea"\']'
def wurl(t): return 'https://he.wikipedia.org/w/index.php?title=Special:Search&go=Go&search=' + quote(t)
done = set()
for sec in sections:
    for node in list(sec.find_all(string=True)):
        if not isinstance(node, NavigableString) or not node.strip(): continue
        if node.find_parent(['a','h2','h3','summary','th']) or node.find_parent(class_='srcbox'): continue
        txt = str(node)
        for pat, title in WIKI:
            if title in done: continue
            m = re.search(r'(?<![\u05d0-\u05ea])(?:[והבלכשמ]{0,2})(' + pat + r')(?![\u05d0-\u05ea])', txt)
            if not m: continue
            a, b = m.span(1)
            link = soup.new_tag('a', href=wurl(title), target='_blank', rel='noopener', **{'class': 'wk', 'data-wt': title, 'title': 'ויקיפדיה: ' + title})
            link.string = txt[a:b]
            node.replace_with(NavigableString(txt[:a]), link, NavigableString(txt[b:]))
            done.add(title)
            break
print('wiki links:', len(done))

body = ''.join(str(s) for s in sections)
words = len(re.findall(r'\S+', BeautifulSoup(body, 'html.parser').get_text()))
mins = max(1, round(words / 200))
toc_html = ''.join(f'<li><a href="#{i}"><span class="tn">{n}</span>{t}</a></li>' for i, n, t in toc)

page = f'''<!DOCTYPE html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>הביננו · עיון בסוגיה · סידור קצר</title>
<meta name="description" content="עיון מסודר בסוגיית תפילת הביננו: המקורות בחז&quot;ל, הראשונים, השולחן ערוך והאחרונים, מהרי&quot;ץ והקומרנא, ולמעשה.">
<link rel="manifest" href="../../manifest.webmanifest">
<link rel="icon" href="../../assets/icon-192.png">
<meta name="theme-color" content="#f5efe3" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141210" media="(prefers-color-scheme: dark)">
<style>
@font-face{{font-family:SH;src:url(../../assets/GuttmanKeren.ttf);font-display:swap}}
@font-face{{font-family:FRL;src:url(../../assets/frl400.woff);font-weight:400;font-display:swap}}
@font-face{{font-family:FRL;src:url(../../assets/frl500.woff);font-weight:500;font-display:swap}}
:root{{color-scheme:light dark;--bg:light-dark(#f5efe3,#141210);--ink:light-dark(#2a2520,#ece5d8);--mut:light-dark(#857a68,#9a8f7d);--line:light-dark(#ddd2bd,#2c2722);--soft:light-dark(#ebe2d1,#1d1a17);--card:light-dark(#fbf7ef,#191613)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth;scroll-padding-top:16px}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:18px/1.8 FRL,"Frank Ruhl Libre",serif;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}}
a{{color:inherit;text-decoration:underline;text-decoration-color:var(--mut);text-decoration-thickness:1px;text-underline-offset:4px;text-decoration-skip-ink:none}}
a:hover{{text-decoration-color:var(--ink)}}
a.wk{{text-decoration-style:dotted;text-decoration-color:var(--mut);cursor:pointer}}
a.sf{{cursor:pointer}}
a.sf::after{{content:"";display:inline-block;width:.42em;height:.42em;margin-inline-start:.25em;border-radius:50%;background:var(--mut);vertical-align:.18em;opacity:.7}}
.sbx{{margin:6px 0 20px;padding:16px 18px 6px;background:var(--card);border-radius:16px;box-shadow:0 1px 0 var(--line),0 8px 28px -18px rgba(0,0,0,.35);max-height:62vh;overflow:auto;animation:sbx .18s ease-out}}
@keyframes sbx{{from{{opacity:0;transform:translateY(-4px)}}}}
@media (prefers-reduced-motion:reduce){{.sbx{{animation:none}}}}
.sbx .h{{position:sticky;top:-16px;background:var(--card);display:flex;justify-content:space-between;align-items:center;gap:10px;font:500 14px/1.4 FRL,serif;color:var(--mut);margin:-16px -18px 10px;padding:12px 18px}}
.sbx .x{{all:unset;cursor:pointer;width:32px;height:32px;display:grid;place-items:center;border-radius:50%;background:var(--soft);color:var(--ink)}}
.sbx p{{margin:0 0 10px;font:19px/1.85 SH,serif}}
.sbx .ft{{font:14px/1.4 FRL,serif;margin:4px 0 12px}}
.wkx p{{font:17px/1.75 FRL,serif}}
.wkx p.ft{{font-size:14px}}
.top{{max-width:760px;margin:0 auto;padding:18px 22px 0;display:flex;gap:18px;font-size:15px;color:var(--mut)}}
.top a{{text-decoration:none}}
header.hero{{max-width:760px;margin:0 auto;padding:56px 22px 40px}}
.kick{{font:500 14px/1 FRL,serif;letter-spacing:.18em;color:var(--mut);margin:0 0 18px}}
h1{{font:400 clamp(64px,18vw,120px)/.95 SH,serif;margin:0 0 22px;letter-spacing:-.01em}}
.deck{{font-size:clamp(20px,5vw,24px);line-height:1.55;margin:0 0 22px;max-width:30em}}
.meta{{font-size:14px;color:var(--mut);margin:0}}
nav.toc{{max-width:760px;margin:0 auto 24px;padding:26px 22px;}}
nav.toc .tt{{font:500 14px/1 FRL,serif;letter-spacing:.18em;color:var(--mut);margin:0 0 14px}}
nav.toc ol{{list-style:none;margin:0;padding:0;columns:2 260px;column-gap:36px}}
nav.toc li{{break-inside:avoid;margin:0 0 8px}}
nav.toc a{{display:flex;gap:12px;text-decoration:none;line-height:1.45;padding:4px 0}}
nav.toc .tn{{font:400 20px/1.2 SH,serif;color:var(--mut);min-width:1.6em}}
main{{max-width:760px;margin:0 auto;padding:0 22px 40px}}
section.ch{{padding:48px 0 8px}}
section.ch h2{{margin:0 0 22px;font:500 clamp(28px,7vw,38px)/1.2 FRL,serif;display:flex;flex-direction:column;gap:6px}}
section.ch h2 .num{{font:400 clamp(44px,12vw,64px)/1 SH,serif;color:var(--mut)}}
h3{{font:500 22px/1.3 FRL,serif;margin:28px 0 12px}}
p{{margin:0 0 18px}}
section.ch>p:first-of-type{{font-size:20px}}
ul,ol{{margin:0 0 20px;padding:0 1.2em 0 0}}
li{{margin:0 0 10px}}
li::marker{{color:var(--mut)}}
strong{{font-weight:500}}
.tw{{overflow-x:auto;margin:8px -22px 26px;padding:0 22px}}
table{{border-collapse:separate;border-spacing:0;width:100%;font-size:16px;line-height:1.55;background:var(--card);border-radius:14px;overflow:hidden}}
th{{text-align:right;font-weight:500;background:var(--soft);padding:12px 14px}}
td{{padding:11px 14px;vertical-align:top}}
tr:nth-child(even) td{{background:light-dark(#f6f0e5,#1b1815)}}
section.feature{{margin:40px -22px 0;padding:48px 22px 24px;background:var(--card);border-radius:28px}}
.srcbox{{background:var(--soft);border-radius:18px;padding:22px 22px 6px;margin:18px 0 22px}}
.srcbox h3{{margin-top:0;font-family:SH,serif;font-weight:400;font-size:26px}}
.srcbox p.q{{font:20px/1.9 SH,serif}}
.srcbox p.ed{{font-size:15px;color:var(--mut)}}
.srcbox ul{{font-size:15px;line-height:1.6}}
details.full{{margin:10px 0 26px}}
details.full summary{{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:10px;padding:10px 18px;border-radius:999px;background:var(--soft);font-weight:500}}
details.full summary::-webkit-details-marker{{display:none}}
details.full summary::before{{content:"+";font-size:20px;line-height:1}}
details.full[open] summary::before{{content:"−"}}
section.coda{{margin-top:36px;padding-top:56px;text-align:center}}
section.coda h2{{align-items:center}}
section.coda p{{font:21px/1.9 SH,serif;max-width:32em;margin:0 auto 18px}}
section.coda p::before{{content:"";display:block;width:6px;height:6px;border-radius:50%;background:var(--mut);margin:0 auto 26px}}
footer{{max-width:760px;margin:0 auto;padding:40px 22px 64px;text-align:center;color:var(--mut);font-size:15px}}
footer .back{{display:inline-block;margin-bottom:14px;padding:12px 22px;border-radius:999px;background:var(--soft);color:var(--ink);text-decoration:none;font-weight:500}}
.up{{position:fixed;left:16px;bottom:16px;width:44px;height:44px;border-radius:50%;background:var(--soft);color:var(--ink);display:grid;place-items:center;text-decoration:none;font-size:20px;opacity:0;pointer-events:none;transition:opacity .2s}}
.up.on{{opacity:.92;pointer-events:auto}}
@media (min-width:900px){{body{{font-size:19px}}}}
@media print{{.top,.up,nav.toc,footer .back{{display:none}}body{{background:#fff}}}}
</style>
</head>
<body>
<div class="top"><a href="../../">סידור קצר</a><a href="../">לסידור הביננו</a></div>
<header class="hero">
<p class="kick">עיון בסוגיה</p>
<h1>הביננו</h1>
<p class="deck">תפילה קצרה לשעת הדחק: מהמשנה והגמרא, דרך הראשונים והשולחן ערוך, ועד מהרי"ץ, הקומרנא ולמעשה.</p>
<p class="meta">{len(toc)} פרקים · כ-{mins} דקות קריאה</p>
</header>
<nav class="toc" aria-label="תוכן העניינים"><p class="tt">תוכן העניינים</p><ol>{toc_html}</ol></nav>
<main>
{body}
</main>
<footer><a class="back" href="../">חזרה לסידור הביננו</a><br>סידור קצר · <a href="https://github.com/YisYov/short-siddur" target="_blank" rel="noopener">קוד פתוח</a></footer>
<a class="up" href="#" aria-label="לראש הדף">↑</a>
<script>

document.querySelectorAll('main a[href*="sefaria.org"]').forEach(a=>{{
 a.classList.add('sf');a.setAttribute('aria-expanded','false');a.title='נפתח כאן. לחיצה נוספת סוגרת';
 a.addEventListener('click',async e=>{{
  if(!location.protocol.startsWith('http'))return;
  e.preventDefault();
  const host=a.closest('p,li,td,blockquote');const anchor=host.closest('table')?host.closest('.tw'):host;
  const old=anchor.nextElementSibling;
  if(old&&old.classList.contains('sbx')){{const same=old.dataset.u===a.href;old.remove();document.querySelectorAll('a.sf[aria-expanded=true]').forEach(x=>x.setAttribute('aria-expanded','false'));if(same)return}}
  const u=new URL(a.href);const ref=decodeURIComponent(u.pathname.slice(1));
  const box=document.createElement('div');box.className='sbx';box.dataset.u=a.href;box.setAttribute('role','region');
  const h=document.createElement('div');h.className='h';
  const t=document.createElement('span');t.textContent=a.textContent+' · טוען...';
  const x=document.createElement('button');x.className='x';x.textContent='✕';x.setAttribute('aria-label','סגור');x.onclick=()=>{{box.remove();a.setAttribute('aria-expanded','false');a.focus()}};
  h.append(t,x);box.append(h);anchor.after(box);a.setAttribute('aria-expanded','true');
  try{{
   const r=await fetch('https://www.sefaria.org/api/v3/texts/'+encodeURIComponent(ref)+'?version=hebrew&return_format=text_only');
   const d=await r.json();const v=(d.versions||[])[0];
   const flat=y=>Array.isArray(y)?y.flatMap(flat):[y];
   const parts=v?flat(v.text).filter(Boolean):[];
   if(!parts.length)throw 0;
   t.textContent=d.heRef||a.textContent;
   parts.forEach(p=>{{const q=document.createElement('p');q.textContent=String(p).replace(/\\s+/g,' ').trim();box.append(q)}});
   if(v.versionTitle){{const s=document.createElement('p');s.className='ft';s.style.color='var(--mut)';s.textContent='מהדורה: '+v.versionTitle;box.append(s)}}
  }}catch(_){{t.textContent=a.textContent+' · לא נטען כאן'}}
  const l=document.createElement('a');l.href=a.href;l.target='_blank';l.rel='noopener';l.textContent='לפתוח בספריא';
  const f=document.createElement('p');f.className='ft';f.append(l);box.append(f);
 }});
}});

document.querySelectorAll('main a.wk').forEach(a=>{{
 a.setAttribute('aria-expanded','false');
 a.addEventListener('click',async e=>{{
  if(!location.protocol.startsWith('http'))return;
  e.preventDefault();
  const host=a.closest('p,li,td,blockquote');const anchor=host.closest('table')?host.closest('.tw'):host;
  const old=anchor.nextElementSibling;
  if(old&&old.classList.contains('sbx')){{const same=old.dataset.u===a.href;old.remove();document.querySelectorAll('a[aria-expanded=true]').forEach(x=>x.setAttribute('aria-expanded','false'));if(same)return}}
  const box=document.createElement('div');box.className='sbx wkx';box.dataset.u=a.href;box.setAttribute('role','region');
  const h=document.createElement('div');h.className='h';
  const t=document.createElement('span');t.textContent=a.dataset.wt+' · טוען...';
  const x=document.createElement('button');x.className='x';x.textContent='✕';x.setAttribute('aria-label','סגור');x.onclick=()=>{{box.remove();a.setAttribute('aria-expanded','false');a.focus()}};
  h.append(t,x);box.append(h);anchor.after(box);a.setAttribute('aria-expanded','true');
  let url='https://he.wikipedia.org/wiki/'+encodeURIComponent(a.dataset.wt.replace(/ /g,'_'));
  try{{
   const r=await fetch('https://he.wikipedia.org/api/rest_v1/page/summary/'+encodeURIComponent(a.dataset.wt.replace(/ /g,'_'))+'?redirect=true');
   if(!r.ok)throw 0;const d=await r.json();
   t.textContent=d.title||a.dataset.wt;
   if(d.content_urls&&d.content_urls.desktop)url=d.content_urls.desktop.page;
   (d.extract||'').split(/\\n+/).filter(Boolean).forEach(p=>{{const q=document.createElement('p');q.textContent=p;box.append(q)}});
   if(!d.extract)throw 0;
  }}catch(_){{t.textContent=a.dataset.wt+' · לא נטען כאן'}}
  const l=document.createElement('a');l.href=url;l.target='_blank';l.rel='noopener';l.textContent='לערך המלא בוויקיפדיה';
  const f=document.createElement('p');f.className='ft';f.append(l);box.append(f);
 }});
}});
const up=document.querySelector('.up');addEventListener('scroll',()=>up.classList.toggle('on',scrollY>900),{{passive:true}});
if('serviceWorker' in navigator){{window.addEventListener('load',()=>{{if(navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{{}});navigator.serviceWorker.register('../../sw.js').catch(()=>{{}})}})}}
</script>
<script data-goatcounter="https://yiyo.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''
out = ROOT / 'havinenu/iyun/index.html'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding='utf-8')
print('ok', len(toc), 'sections', words, 'words')
