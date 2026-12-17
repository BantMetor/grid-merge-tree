"""Vector figures and tables drawn from the examples and benchmark CSV."""
from reportlab.lib.colors import HexColor as color
from summary import sizes, families, values

ink, blue, rust, fog, gray = map(color, ("#172737","#006c75","#ac482a","#eaf4f4","#485f72"))
rule = color("#becdd1")
white = color("#ffffff")


def label(c,x,y,s,size=8,fill=gray,font="UI",align="left"):
    c.setFont(font,size)
    c.setFillColor(fill)
    {"left":c.drawString,"right":c.drawRightString,"center":c.drawCentredString}[align](x,y,str(s))


def line(c,x,y,a,b,fill=rule,width=.55):
    c.setStrokeColor(fill)
    c.setLineWidth(width)
    c.line(x,y,a,b)


def box(c,x,y,w,h,fill):
    c.setFillColor(fill)
    c.rect(x,y,w,h,fill=1,stroke=0)


def dot(c,x,y,r=1.25,fill=blue):
    c.setFillColor(fill)
    c.circle(x,y,r,fill=1,stroke=0)


def intro(c,w,h):
    m = 8
    n = m*m
    pts = list(range(0,n,m))+list(range(1,n,m))+[i for i in range(n) if i%m>1]
    for j in range(2):
        x0 = j*(w/2+6)
        extent = w/2-6
        label(c,x0,h-12,["A     A prefix cuts four cells","B     A retained strip boundary"][j],8.5,ink,"UIB")
        y0,ht = 32,h-54
        X = lambda i: x0+extent*i/n
        Y = lambda k: y0+ht*k/n
        box(c,x0,y0,extent,ht,color("#f5f7f9"))
        box(c,x0,y0,extent*m/n,ht,fog)
        for a in [0,16,32,48,64]:
            line(c,X(a),y0,X(a),y0+ht)
            line(c,x0,Y(a),x0+extent,Y(a))
        if j: line(c,X(m),y0,X(m),y0+ht,blue,1.3)
        else:
            c.setDash(2,2)
            line(c,X(m),y0,X(m),y0+ht,rust,1.1)
            c.setDash()
        for i,k in enumerate(pts):
            dot(c,X(i+.5),Y(k+.5),1.32,blue if i<m else ink)
    label(c,0,17,"Figure 1.   Double, m = 8. The points left of the cut form the requested prefix.",8.5,gray)
    label(c,0,5,"Panel B illustrates retaining a boundary. The full merge rule is given in §3.",8.5,gray)


def algorithm(c,w,h):
    box(c,0,6,w,h-10,fog)
    lines = [
        "Pair strips (0,1), (2,3), … on each axis. Leave the last strip alone if b is odd.",
        "Keep pairs of total degree at most 4e/b. Let k be the smallest eligible count over axes.",
        "On each axis merge its first k eligible pairs simultaneously. Other strips stay single.",
        "Group old cells by their new indices. Join each nonempty group. Set b to b − k."
    ]
    for i,s in enumerate(lines):
        label(c,12,h-20-17*i,f"{i+1:02d}",8.5,blue,"UIB")
        label(c,34,h-20-17*i,s,10.5,ink,"Body")


def tiles(c,w,h):
    s = h-42
    left = (w-2*s-94)/2
    sub = [1,3,0,2]
    for panel,title in enumerate(["A    Four interleaved copies","B    A single local copy"]):
        x0 = left+panel*(s+94)
        label(c,x0+s/2,h-10,title,8,ink,"UIB","center")
        y0 = 23
        box(c,x0,y0,s,s,color("#f3f6f8"))
        m = 1 if panel else 2
        for a in range(1,m):
            line(c,x0+s*a/m,y0,x0+s*a/m,y0+s)
            line(c,x0,y0+s*a/m,x0+s,y0+s*a/m)
        if panel:
            for a in range(1,4):
                line(c,x0+s*a/4,y0,x0+s*a/4,y0+s)
                line(c,x0,y0+s*a/4,x0+s,y0+s*a/4)
        for i in range(m):
            for j in range(m):
                for k in range(16):
                    y = 4*sub[k//4]+sub[k%4]
                    a = (k+(j+.5)/m)/16
                    b = (y+(i+.5)/m)/16
                    if not panel:
                        a,b = (i+.25+a/2)/m,(j+.25+b/2)/m
                    dot(c,x0+s*a,y0+s*b,1.14 if not panel else 2.15,blue if i==j else rust)
    label(c,w/2,7,"Figure 2.   The construction with m = 2 and h = 2. Panel B magnifies the occupied central square.",8.15,gray,"UI","center")


def separation(c,w,h):
    import math
    names = ["Grid merge","Dyadic","kd"]
    colors = [blue,rust,gray]
    for a,f in enumerate(["double","layers"]):
        x0 = a*(w/2+5)+28
        span = w/2-42
        label(c,x0,h-11,["Double","Layers"][a],9,ink,"UIB")
        X = lambda j: x0+span*j/4
        Y = lambda v: 34+(math.log2(v)-5)*(h-60)/6
        for pw in [5,7,9,11]:
            line(c,x0,Y(2**pw),X(4),Y(2**pw))
            label(c,x0-5,Y(2**pw)-2.5,str(2**pw),7,gray,"UI","right")
        for j,n in enumerate(sizes):
            label(c,X(j),21,f"{n//1024}k",7,gray,"UI","center")
        for k in [2,1,0]:
            pts = [(X(j),Y(values(f,n,"prefix_max")[k])) for j,n in enumerate(sizes)]
            for p,q in zip(pts,pts[1:]): line(c,*p,*q,colors[k],1.25)
            for p in pts: dot(c,*p,1.85,colors[k])
    for j,x in enumerate([w-148,w-77,w-24]):
        dot(c,x,h-8,2.2,colors[j])
        label(c,x+6,h-10.5,names[j],7.8,colors[j])
    label(c,0,4,"Figure 3.   Maximum prefix calls versus point count, on log scales. Here k = 1,024. Data from §9.",8.3)


def table(c,w,h):
    label(c,0,h-13,"Table 1.   n = 262,144. Entries in each group follow the order G (grid merge), D (dyadic), K (kd).",8.5,ink)
    y = h-35
    box(c,0,y-19,w,33,fog)
    x0,dx = 68,(w-70)/9
    label(c,5,y-9,"Support",8.1,ink,"UIB")
    for j,title in enumerate(["Maximum prefix calls","Mean calls / operation","Time (µs / operation)"]):
        left = x0+j*3*dx
        label(c,left+1.5*dx,y+2,title,7.85,blue,"UIB","center")
        for k,s in enumerate("GDK"):
            label(c,left+(k+.5)*dx,y-13,s,7.8,ink,"UIB","center")
    for i,f in enumerate(families):
        row = y-33-18*i
        if i%2==1: box(c,0,row-5,w,18,color("#f3f6f8"))
        label(c,5,row,f.title(),8.25,ink,"UI")
        for j,field in enumerate(["prefix_max","mean_visits","us_per_op"]):
            for k,v in enumerate(values(f,262144,field)):
                val = [f"{v:,.0f}",f"{v:.1f}",f"{v:.2f}"][j]
                label(c,x0+(3*j+k+.5)*dx,row,val,8.3,blue if k==0 else ink,"UI","center")
    line(c,0,row-6,w,row-6)
    for j in (3,6): line(c,x0+j*dx,row-6,x0+j*dx,y+14)


figures = {"intro":(intro,168),"algorithm":(algorithm,90),"tiles":(tiles,155),
           "separation":(separation,164),"table":(table,191)}
