# A5 design scaled to A4 pages (for the printer's own booklet mode). Frame open on the fold side.
from pypdf import PdfReader,PdfWriter,PageObject,Transformation
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
import io,sys
W,H=595.28,841.89
def frame(fold_right,closed=False):
    b=io.BytesIO();c=canvas.Canvas(b,pagesize=(W,H));c.setStrokeColorRGB(.78,.75,.70);c.setLineWidth(.8)
    m=10*mm
    if closed:
        c.rect(m,m,W-2*m,H-2*m);c.save();b.seek(0);return PdfReader(b).pages[0]
    if fold_right: x0,x1,xo=m,W,m      # fold on right: lines run to right edge, outer side = left
    else: x0,x1,xo=0,W-m,W-m
    c.line(x0,m,x1,m);c.line(x0,H-m,x1,H-m);c.line(xo,m,xo,H-m)
    c.save();b.seek(0);return PdfReader(b).pages[0]
for name,out in zip(sys.argv[1::2],sys.argv[2::2]):
    r=PdfReader(f'{name}-a5.pdf');w=PdfWriter()
    for i,p in enumerate(r.pages):
        s=W/float(p.mediabox.width)
        pg=PageObject.create_blank_page(width=W,height=H)
        pg.merge_transformed_page(p,Transformation().scale(s,s))
        pg.merge_page(frame(fold_right=(i%2==0),closed=False))   # RTL booklet: odd pages fold on right
        w.add_page(pg)
    w.write(out)
