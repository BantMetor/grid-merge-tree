"""Rebuild the 10-page manuscript from the edited source, examples and measurements."""
from pathlib import Path
import os
from importlib.util import find_spec
import sys
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import A4

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"experiments"))
from figures import figures, label, line, box, ink, blue, gray, rule, fog

fonts = Path(find_spec("matplotlib").origin).parent/"mpl-data/fonts/ttf"
for key,fn in {"Body":"STIXGeneral","Bold":"STIXGeneralBol","UI":"DejaVuSans",
               "UIB":"DejaVuSans-Bold"}.items():
    pdfmetrics.registerFont(TTFont(key,str(fonts/(fn+".ttf"))))
pdfmetrics.registerFontFamily("Body",normal="Body",bold="Bold")

targets = [
    "https://doi.org/10.4230/LIPIcs.ITCS.2021.35",
    "https://doi.org/10.1016/j.comgeo.2023.102030",
    "https://arxiv.org/abs/1307.3073",
    "https://arxiv.org/abs/2310.04236",
    "https://doi.org/10.4230/LIPIcs.ESA.2026.92",
    "https://doi.org/10.1007/s00454-008-9114-6",
    "https://arxiv.org/abs/0907.1131",
    "https://doi.org/10.1016/j.jcta.2004.04.002"
]
paper = root/"output/pdf/grid-merge-trees.pdf"
paper.parent.mkdir(parents=True,exist_ok=True)
# Reproducible PDF metadata, using the draft date in UTC.
os.environ.setdefault("SOURCE_DATE_EPOCH","1797465600")
c = Canvas(str(paper),pagesize=A4,invariant=1)
title = "Grid Merge Trees for Adaptive Orthogonal Range Updates"
c.setTitle(title)
c.setSubject("Adaptive range updates and a laminar lower bound")
c.setKeywords("orthogonal range searching, partition trees, pattern avoidance")
c.setAuthor("Research draft")
W,H = A4
x = 53
w = W-2*x
top, bottom = H-63,59
sections = ["Overview","Context and model","Simultaneous coarsening","Cost of an operation",
            "Laminar lower bound","Proof of the obstruction","Consequences and limits",
            "Explicit separations","Experiments","Verification and references"]
pages = (root/"paper/manuscript.md").read_text(encoding="utf-8").split("\n---\n")
assert len(pages) == len(sections)


def layout(data,fs,draw=False):
    y = top
    for raw in data.splitlines():
        if not raw.strip(): continue
        if raw.startswith("@"):
            fun,h = figures[raw[1:]]
            y -= h
            if draw:
                c.saveState()
                c.translate(x,y)
                fun(c,w,h)
                c.restoreState()
            y -= 6
            continue
        font,size,lead,fill,align,pad,gap,extra = "Body",fs,1.31*fs,ink,4,0,6.5,0
        s = raw
        link = None
        if raw.startswith("# "):
            font,size,lead,align,gap = "Bold",27,28.8,0,7
            s = "Grid Merge Trees for Adaptive<br/>Orthogonal Range Updates"
        elif raw.startswith("## "):
            font,size,lead,align,fill,gap = "UIB",15,20,0,ink,9
            s = raw[3:]
            if y < top: y -= 5
            if s=="Abstract": size,lead,fill,gap = 11,14,blue,3
        elif raw.startswith("### "):
            font,size,lead,align,fill,gap = "UIB",10.1,14,0,blue,4
            s = raw[4:]
            y -= 3
        elif raw.startswith("> "):
            s = raw[2:]
            k = s.index(".")+1
            s = "<b>"+s[:k]+"</b>"+s[k:]
            pad,extra,gap = 11,6,7
        elif raw.startswith("= "):
            s = raw[2:]
            size,lead,fill,align,gap = fs+.7,fs*1.62,blue,1,6
        elif raw.startswith("! "):
            s = raw[2:]
            size = 10.1 if s.startswith("Fixed") else 8.1
            font,lead,fill,align,gap = "UI",size*1.42,blue,0,9
        elif raw.startswith("["):
            size,lead,gap,align = fs*.913,fs*1.07,4,0
            link = targets[int(raw[1])-1]
        elif raw.startswith("Proof."):
            s = "<b>Proof.</b>"+s[6:]
        s = s.replace("<sub>",'<sub rise="2.4" size="8.6">')
        s = s.replace("</sup>","</super>").replace("<sup>",'<super rise="4.3" size="8.6">')
        if raw.startswith("= ") and "     " in s:
            s,eq = s.rsplit(" ",1)
            s = s.rstrip()
            if draw: label(c,x+w-2,y-fs,eq,9,gray,"UI","right")
        style=ParagraphStyle("s",fontName=font,fontSize=size,leading=lead,alignment=align,
                             textColor=fill,splitLongWords=False,spaceShrinkage=.02)
        p = Paragraph(s,style)
        _,ph = p.wrap(w-pad*2,1000)
        if draw:
            if extra:
                box(c,x,y-ph-2*extra,w,ph+2*extra,fog)
                box(c,x,y-ph-2*extra,2.2,ph+2*extra,blue)
            p.drawOn(c,x+pad,y-ph-extra)
            if link: c.linkURL(link,(x,y-ph,x+w,y),relative=0)
        y -= ph + 2*extra + gap
    return y+gap


for j,data in enumerate(pages):
    page = j+1
    c.bookmarkPage("sec"+str(page))
    c.addOutlineEntry(sections[j],"sec"+str(page))
    label(c,x,H-36,"GRID MERGE TREES" if j else "DATA STRUCTURES     /     RESEARCH DRAFT",8,blue,"UIB")
    label(c,W-x,H-36,sections[j],8,gray,"UI","right")
    line(c,x,H-45,W-x,H-45)
    line(c,x,43,W-x,43)
    label(c,x,27,"Research draft   /   Not peer reviewed",7.8,gray)
    label(c,W-x,27,f"{page:02d}    /    {len(pages)}",7.8,ink,"UIB","right")
    fs = 11.5
    while layout(data,fs)<bottom and fs>9.7:
        fs = round(fs-.05,2)
    end = layout(data,fs,True)
    print(f"page {page:2d}   body {fs:.2f} pt   bottom {end:.1f}")
    if end < bottom: raise ValueError(f"overflow on page {page}")
    c.showPage()
c.save()
