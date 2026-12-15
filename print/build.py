import re,sys,json
from playwright.sync_api import sync_playwright
APP='file:///home/claude/short-siddur/havinenu/index.html'
TRANSFORM=r"""
(()=>{
const sid=document.getElementById('sid');
const keep={'מוריד הטל / משיב הרוח':1,'במוצאי שבת ויום טוב':1,'בימות הגשמים':1};
const word={'בראש חודש ובחול המועד':'בראש חודש ובחול המועד: יעלה ויבוא','בחנוכה ובפורים':'בחנוכה ובפורים: על הניסים'};
sid.querySelectorAll('button.add').forEach(btn=>{
  const lab=btn.textContent.replace('+','').trim();const box=btn.nextElementSibling;
  if(keep[lab]){box.hidden=false;box.classList.add('pr');
     if(lab!=='מוריד הטל / משיב הרוח')box.querySelectorAll('.ik').forEach(k=>k.textContent=lab);
     box.querySelectorAll('.ik').forEach(k=>{if(k.textContent.includes('שמיני עצרת'))k.textContent='בחורף';});
     btn.remove();}
  else if(word[lab]){const n=document.createElement('div');n.className='wd';n.textContent=word[lab];btn.replaceWith(n);box&&box.remove();}
  else{btn.remove();box&&box.remove();}
});
sid.querySelectorAll('.fin,.nt').forEach(e=>e.remove());
const zm=document.getElementById('zm');if(zm){const b=zm.closest('.b');zm.remove();
  b.querySelectorAll('.nt').forEach(n=>n.remove());}
const two=t=>{const a=t.split('·').map(x=>x.trim()).filter(Boolean);return a[0].length<=2?a.join(' · '):a.join('<br>');};
sid.querySelectorAll('.sh').forEach(s=>{s.innerHTML=two(s.textContent);});
sid.querySelectorAll('.b').forEach(b=>{const l=b.querySelector('.lab');if(!l)return;
  if(b.classList.contains('kol')){const h=document.createElement('div');h.className='hvh';h.textContent=l.textContent.replace(/\s*·\s*/,' · ');l.replaceWith(h);}
  else l.innerHTML=two(l.textContent);});
sid.querySelectorAll('.sh,.lab').forEach(x=>{let t=x.nextElementSibling;while(t&&!t.classList.contains('l'))t=t.nextElementSibling;if(t)t.prepend(x);});
return sid.innerHTML;})()
"""
def fix(s):
    s=s.replace('יהוה',"ה'")
    s=re.sub('(א[\u0591-\u05C7]*ל)\u05B9(ה)','\\1\u05D5\u05B9\\2',s)  # אלוהינו with vav
    return s
CSS=open('/home/claude/print/print.css',encoding='utf-8').read()
def card(t,k,title,sub,src,out,mid=False,target=None,maxfs=99,fixfs=None,balance=False):
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page()
        pg.route('**/gc.zgo.at/**',lambda r:r.abort())
        pg.goto(APP);pg.evaluate(f"localStorage.setItem('hav-st',JSON.stringify({{n:'ashk',t:'{t}',k:'{k}',z:'mn'}}))");pg.reload();pg.wait_for_timeout(600)
        body=pg.evaluate(TRANSFORM)
        if mid:
            body=pg.evaluate("(()=>{const s=document.getElementById('sid');s.querySelectorAll(':scope > *').forEach(e=>{if(!e.classList.contains('hv'))e.remove()});return s.innerHTML})()")
            body='<p class="ins">אחרי ברכת "הָאֵל הַקָּדוֹשׁ" אומר:</p>'+body+'<p class="ins">וממשיך "רְצֵה" עד סוף התפילה.</p>'
        body=fix(body)
        if True:
            html=f"""<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><style>{CSS}</style></head><body>

<header><h1>{title}</h1><p class="sub">{sub}</p></header>
{"" if mid else "<p class=open>"+fix("אֲדֹנָי שְׂפָתַי תִּפְתָּח וּפִי יַגִּיד תְּהִלָּתֶֽךָ:")+"</p>"}
<main>{body}</main>
<footer>{src}</footer></body></html>"""
        open(out+'.html','w',encoding='utf-8').write(html)
        from pypdf import PdfReader
        pg2=b.new_page(viewport={'width':461,'height':800});pg2.goto('file:///home/claude/print/'+out+'.html');pg2.wait_for_timeout(800)
        target=target or 4
        if balance:
            pg2.evaluate("(()=>{const L=[...document.querySelectorAll('main .l')];let i=Math.ceil(L.length/2);while(i<L.length&&L[i].previousElementSibling&&L[i].previousElementSibling.classList.contains('ib'))i++;L[i].style.breakBefore='page';})()")
        for fs in [22,21,20,19.5,19,18.5,18,17.5,17,16.5,16,15.5,15,14.5,14,13.75,13.5,13.25,13,12.75,12.5,12.25,12,11.75,11.5]:
            if fixfs: fs=fixfs
            if fs>maxfs: continue
            pg2.evaluate(f"document.documentElement.style.setProperty('--fs','{fs}pt')")
            if not fixfs and pg2.evaluate("[...document.querySelectorAll('main .l')].some(l=>l.getClientRects().length>1||l.getBoundingClientRect().height>parseFloat(getComputedStyle(l).lineHeight)*1.6)"): continue
            pg2.pdf(path=out+'-a5.pdf',width='148mm',height='210mm',print_background=True,prefer_css_page_size=True)
            n=len(PdfReader(out+'-a5.pdf').pages)
            if n<=target or fixfs: print(out,fs,n);break
        b.close()
PRE='מקור: ברכות ראשונות ואחרונות, סידור אשכנז מהדורת מצודה 1981 (ספריא).'
card('kol','km','מֵעֵין כָּל בְּרָכָה וּבְרָכָה','נוסח אשכנז · הברכות האמצעיות כשלחן הטהור (קומרנא)',
 PRE+' הברכות האמצעיות: שלחן הטהור לרבי יצחק אייזיק יהודה יחיאל ספרין מקומרנא, סי\' ק"י. ניקוד הברכות האמצעיות: Claude, טרם הוגה.<br>yisyov.github.io/short-siddur','kolkm')
card('bavli','ca','הֲבִינֵנוּ','נוסח אשכנז · הביננו כבבלי',
 PRE+' הביננו: בבלי ברכות כט ע"א. ההוספות לחורף ולמוצאי שבת, למתפלל מתוך הכתב (מהרי"ץ, עץ חיים).<br>yisyov.github.io/short-siddur','bavli')

card('kol','km','מֵעֵין כָּל בְּרָכָה וּבְרָכָה','נספח לסידור · הברכות האמצעיות כשלחן הטהור (קומרנא)',
 'שלחן הטהור לרבי יצחק אייזיק יהודה יחיאל ספרין מקומרנא, סי\' ק"י. ניקוד: Claude, טרם הוגה.<br>yisyov.github.io/short-siddur','kolkm-mid',True,target=2,balance=True)
card('bavli','ca','הֲבִינֵנוּ','נספח לסידור · הביננו כבבלי',
 'בבלי ברכות כט ע"א. ההוספות לחורף ולמוצאי שבת, למתפלל מתוך הכתב (מהרי"ץ, עץ חיים).<br>yisyov.github.io/short-siddur','bavli-mid',True,target=1,maxfs=15)
