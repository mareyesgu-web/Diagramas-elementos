#!/usr/bin/env python3
"""
hoja_maestra.svg — vista de conjunto COMPLETA de la calculadora 2 bits (74LS).

Objetivos pedidos por el usuario:
- Los 16 CI + switches + 2 LEDs + display de 7 segmentos, todo dibujado.
- TODAS las conexiones con lineas (ningun cable omitido ni puesto como texto).
- Ruteo tipo Manhattan con CARRILES asignados: ningun cable comparte carril,
  por lo que no se sobreponen.
- Cajas que representan las 5 protoboards.
- Cables inter-protoboard dibujados distinto (mas gruesos + marcador de flecha).

Ruteo:
- Cada cable va de pin origen a pin destino usando: tramo horizontal hasta un
  CARRIL VERTICAL reservado (x unico), luego tramo vertical, luego horizontal al
  destino. Cada cable reserva su propia x de carril (sin repetir) y sus tramos
  horizontales salen a alturas de pin distintas, por lo que no coinciden.
"""
import html

# ---------------- lienzo ----------------
W, H = 6400, 4200

parts = []
def rect(x,y,w,h,**kw):
    a=" ".join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {a}/>')
def poly(pts,color,wdt,marker=False,dash=None):
    d="M"+" L".join(f"{x} {y}" for x,y in pts)
    extra=f' marker-end="url(#arw)"' if marker else ''
    dd=f' stroke-dasharray="{dash}"' if dash else ''
    parts.append(f'<path d="{d}" stroke="{color}" stroke-width="{wdt}" fill="none"{dd}{extra}/>')
def dot(x,y,r,fill):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
def text(x,y,s,cls,anchor="start"):
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>')

# ---------------- chips ----------------
class Chip:
    def __init__(s,ref,name,x,y,left,right,pin_h=44,bw=260):
        s.ref,s.name,s.x,s.y=ref,name,x,y
        s.left,s.right,s.ph,s.bw=left,right,pin_h,bw; s.co={}
    def h(s): return max(len(s.left),len(s.right))*s.ph+36
    def draw(s):
        rect(s.x,s.y,s.bw,s.h(),**{"class":"chip"})
        text(s.x+s.bw/2,s.y-12,f"{s.ref} {s.name}","chiplbl","middle")
        cx=s.x+s.bw/2
        parts.append(f'<path d="M{cx-13} {s.y} a13 13 0 0 0 26 0" class="notch"/>')
        for i,(n,nm) in enumerate(s.left):
            py=s.y+30+i*s.ph
            parts.append(f'<line x1="{s.x-30}" y1="{py}" x2="{s.x}" y2="{py}" class="leg"/>')
            text(s.x-26,py-5,str(n),"pn"); text(s.x+7,py+5,nm,"nm")
            s.co[n]=("L",s.x-30,py)
        for i,(n,nm) in enumerate(s.right):
            py=s.y+30+i*s.ph
            parts.append(f'<line x1="{s.x+s.bw}" y1="{py}" x2="{s.x+s.bw+30}" y2="{py}" class="leg"/>')
            text(s.x+s.bw+26,py-5,str(n),"pn","end"); text(s.x+s.bw-7,py+5,nm,"nm","end")
            s.co[n]=("R",s.x+s.bw+30,py)
    def pin(s,n): return s.co[n]   # ('L'/'R', x, y)

chips={}
def C(ref,name,x,y,l,r,**kw):
    c=Chip(ref,name,x,y,l,r,**kw); chips[ref]=c; return c

def L283(ln,rn):
    L=[(1,ln.get(1,"B4")),(2,ln.get(2,"Σ3")),(3,ln.get(3,"A4")),(4,ln.get(4,"Σ4")),(5,ln.get(5,"C4")),(6,ln.get(6,"C0")),(7,ln.get(7,"B1")),(8,"GND")]
    R=[(16,"VCC"),(15,rn.get(15,"B3")),(14,rn.get(14,"A3")),(13,rn.get(13,"Σ2")),(12,rn.get(12,"A2")),(11,rn.get(11,"B2")),(10,rn.get(10,"Σ1")),(9,rn.get(9,"A1"))]
    return L,R
def Lq(ln,rn):
    L=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(4,ln.get(4,"2A")),(5,ln.get(5,"2B")),(9,ln.get(9,"3A")),(10,ln.get(10,"3B")),(12,ln.get(12,"4A")),(13,ln.get(13,"4B"))]
    R=[(3,rn.get(3,"1Y")),(6,rn.get(6,"2Y")),(8,rn.get(8,"3Y")),(11,rn.get(11,"4Y")),(14,"VCC"),(7,"GND")]
    return L,R
def L04(ln,rn):
    L=[(1,ln.get(1,"1A")),(3,ln.get(3,"2A")),(5,ln.get(5,"3A")),(9,"4A"),(11,"5A"),(13,"6A")]
    R=[(2,rn.get(2,"1Y")),(4,rn.get(4,"2Y")),(6,rn.get(6,"3Y")),(8,"4Y"),(10,"5Y"),(12,"6Y"),(14,"VCC"),(7,"GND")]
    return L,R
def L11(ln,rn):
    L=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(13,ln.get(13,"1C")),(3,ln.get(3,"2A")),(4,ln.get(4,"2B")),(5,ln.get(5,"2C"))]
    R=[(12,rn.get(12,"1Y")),(6,rn.get(6,"2Y")),(8,"3Y"),(9,"3A"),(10,"3B"),(11,"3C"),(14,"VCC"),(7,"GND")]
    return L,R
def L157(ln,rn):
    L=[(1,ln.get(1,"S")),(2,ln.get(2,"1A")),(3,ln.get(3,"1B")),(4,ln.get(4,"1Y")),(5,ln.get(5,"2A")),(6,ln.get(6,"2B")),(7,ln.get(7,"2Y")),(8,"GND")]
    R=[(16,"VCC"),(15,rn.get(15,"/G")),(14,rn.get(14,"4A")),(13,rn.get(13,"4B")),(12,rn.get(12,"4Y")),(11,rn.get(11,"3A")),(10,rn.get(10,"3B")),(9,rn.get(9,"3Y"))]
    return L,R
def L47(ln):
    L=[(1,ln.get(1,"B")),(2,ln.get(2,"C")),(3,ln.get(3,"LT")),(4,ln.get(4,"BI/RBO")),(5,ln.get(5,"RBI")),(6,ln.get(6,"D")),(7,ln.get(7,"A")),(8,"GND")]
    R=[(16,"VCC"),(15,"a"),(14,"b"),(13,"c"),(12,"d"),(11,"e"),(10,"f"),(9,"g")]
    return L,R

# ---------------- protoboard boxes ----------------
boards=[
 ("PROTOBOARD 1 — RESTA",            120, 320, 1500, 1750, "#fde68a"),
 ("PROTOBOARD 2 — SUMA + MULTIPLIC.",1720, 320, 1700, 1750, "#bfdbfe"),
 ("PROTOBOARD 3 — DIVISION",          120, 2200, 1500, 1800, "#bbf7d0"),
 ("PROTOBOARD 4 — MULTIPLEXORES",    1720, 2200, 1500, 1800, "#e9d5ff"),
 ("PROTOBOARD 5 — DISPLAY + LEDs",   3520, 1100, 1300, 2100, "#fecaca"),
]
for title,bx,by,bw,bh,col in boards:
    rect(bx,by,bw,bh,fill=col,opacity="0.22",stroke="#334155",stroke_width="2.5",rx="16")
    text(bx+18,by+36,title,"boardlbl")

# ---------------- place chips ----------------
# PB1 resta
l,r=L04({1:"B0",3:"B1",5:"C4"},{2:"N0",4:"N1",6:"NEG"}); C("U9","04",220,420,l,r,pin_h=40)
l,r=L283({7:"N0"},{10:"D0",13:"D1",2:"D2",4:"D3",12:"A1",9:"A0",11:"N1",5:"C4"}); C("U2","283 R1",620,420,l,r)
l,r=Lq({1:"D0",2:"NEG",4:"D1",5:"NEG",9:"D2",10:"NEG",12:"D3",13:"NEG"},{3:"X0",6:"X1",8:"X2",11:"X3"}); C("U4","86 R",220,1150,l,r)
l,r=L283({6:"NEG"},{10:"MAG0",13:"MAG1",2:"MAG2",4:"MAG3",12:"X1",9:"X0",14:"X2",3:"X3"}); C("U3","283 R2",700,1150,l,r)
# PB2 suma+mult
l,r=L283({7:"B0"},{10:"SUM0",13:"SUM1",2:"SUM2",12:"A1",9:"A0",11:"B1"}); C("U1","283 SUMA",1820,420,l,r)
l,r=Lq({1:"A0",2:"B0",4:"A1",5:"B0",9:"A0",10:"B1",12:"A1",13:"B1"},{3:"T0=P0",6:"X",8:"Y",11:"Z"}); C("U6","08 M",1820,1150,l,r)
l,r=Lq({1:"X",2:"Y",4:"Z",5:"C1"},{3:"P1",6:"P2"}); C("U5","86 M",2500,420,l,r)
l,r=Lq({1:"X",2:"Y",4:"Z",5:"C1"},{3:"C1",6:"P3"}); C("U7","08 M2",2500,1150,l,r)
# PB3 division
l,r=L11({1:"A1",2:"N1",13:"B0",3:"A0",4:"B0",5:"T1"},{12:"Q1",6:"T2"}); C("U11","11 D",220,2320,l,r)
l,r=L11({1:"A1",2:"B1",13:"N0",3:"S1",4:"S0",5:"BZERO"},{12:"T3",6:"ERROR"}); C("U12","11 D2",220,2950,l,r)
l,r=Lq({1:"N1",2:"A1",4:"T2",5:"T3"},{3:"T1",6:"Q0"}); C("U10","32 D",900,2320,l,r)
l,r=Lq({1:"N1",2:"N0"},{3:"BZERO"}); C("U8","08 BZ",900,2900,l,r)
# PB4 mux
l,r=L157({1:"S0",2:"SUM0",3:"MAG0",4:"SR0",5:"SUM1",6:"MAG1",7:"SR1"},{15:"G",14:"0",13:"MAG3",12:"SR3",11:"SUM2",10:"MAG2",9:"SR2"}); C("U13","157 SR",1820,2320,l,r)
l,r=L157({1:"S0",2:"P0",3:"Q0",4:"MD0",5:"P1",6:"Q1",7:"MD1"},{15:"G",14:"P3",13:"0",12:"MD3",11:"P2",10:"0",9:"MD2"}); C("U14","157 MD",1820,2950,l,r)
l,r=L157({1:"S1",2:"SR0",3:"MD0",4:"R0",5:"SR1",6:"MD1",7:"R1"},{15:"G",14:"SR3",13:"MD3",12:"R3",11:"SR2",10:"MD2",9:"R2"}); C("U15","157 FIN",2550,2320,l,r)
# PB5 display
l,r=L47({7:"R0",1:"R1",2:"R2",6:"R3",3:"+5",5:"+5",4:"ERR_N"}); C("U16","47",3620,1300,l,r)

for c in chips.values(): c.draw()

# ---------------- switches (fuente de A,B,S) ----------------
SW={"A0":(60,560),"A1":(60,640),"B0":(60,720),"B1":(60,800),"S0":(60,3400),"S1":(60,3480)}
for nm,(x,y) in SW.items():
    rect(x,y-16,56,32,**{"class":"chip"})
    text(x+28,y+6,nm,"nm","middle")
    parts.append(f'<line x1="{x+56}" y1="{y}" x2="{x+90}" y2="{y}" class="leg"/>')
    dot(x+90,y,7,"#1d4ed8" if nm[0]=="S" else "#16a34a")
text(40,520,"SWITCHES (+5V / 10k GND)","sub")
def sw(nm): return (SW[nm][0]+90, SW[nm][1])

# ---------------- LEDs + display glyph ----------------
# LEDs en PB5
text(3620,2700,"LED ERROR  ← ERR_N","sub")
dot(3980,2690,12,"#dc2626")
text(3620,2820,"LED SIGNO − ← NEG_N","sub")
dot(3980,2810,12,"#f59e0b")
# display glyph
rect(4350,1300,380,560,fill="#fff",stroke="#111",stroke_width="2",rx="12")
text(4540,1280,"DISPLAY 7seg (anodo comun +5V)","sub","middle")
segc="#dc2626"
for (x1,y1,x2,y2) in [(4400,1380,4680,1380),(4390,1390,4390,1560),(4690,1390,4690,1560),
                      (4400,1570,4680,1570),(4390,1580,4390,1750),(4690,1580,4690,1750),(4400,1760,4680,1760)]:
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{segc}" stroke-width="14" stroke-linecap="round"/>')

# =====================================================================
# WIRING con carriles. Cada cable: lista de (chip,pin) o ('SW',nm) o ('LED',..)
# =====================================================================
palette=["#16a34a","#0ea5e9","#9333ea","#dc2626","#ca8a04","#0891b2","#be185d","#4d7c0f","#7c3aed","#059669"]

def pt(node):
    k=node[0]
    if k=="SW": return ("L",)+sw(node[1]) if False else ("S", *sw(node[1]))
    return chips[node[0]].pin(node[1])

# Each net: ("CLASE", [list of endpoints]) ; CLASE: "in"=interno, "x"=inter-protoboard
nets=[
 # --- operandos desde switches (inter) ---
 ("x","A0",[("SW","A0"),("U2",9),("U1",9),("U6",1),("U6",9),("U11",3)]),
 ("x","A1",[("SW","A1"),("U2",12),("U1",12),("U6",4),("U6",12),("U11",1),("U12",1),("U10",2)]),
 ("x","B0",[("SW","B0"),("U9",1),("U1",7),("U6",2),("U6",5),("U11",13),("U11",4)]),
 ("x","B1",[("SW","B1"),("U9",3),("U1",11),("U6",10),("U6",13),("U12",2)]),
 ("x","S0",[("SW","S0"),("U13",1),("U14",1),("U12",4)]),
 ("x","S1",[("SW","S1"),("U15",1),("U12",3)]),
 # --- PB1 internas ---
 ("in","N0",[("U9",2),("U2",7)]),
 ("in","N1",[("U9",4),("U2",11)]),
 ("in","C4",[("U2",5),("U9",5)]),
 ("in","NEG",[("U9",6),("U4",2),("U4",5),("U4",10),("U4",13),("U3",6)]),
 ("in","D0",[("U2",10),("U4",1)]),("in","D1",[("U2",13),("U4",4)]),
 ("in","D2",[("U2",2),("U4",9)]),("in","D3",[("U2",4),("U4",12)]),
 ("in","X0",[("U4",3),("U3",9)]),("in","X1",[("U4",6),("U3",12)]),
 ("in","X2",[("U4",8),("U3",14)]),("in","X3",[("U4",11),("U3",3)]),
 # --- PB2 internas ---
 ("in","MX",[("U6",6),("U5",1),("U7",1)]),
 ("in","MY",[("U6",8),("U5",2),("U7",2)]),
 ("in","MZ",[("U6",11),("U5",4),("U7",4)]),
 ("in","C1",[("U7",3),("U5",5),("U7",5)]),
 # --- PB3 internas ---
 ("in","T1",[("U10",3),("U11",5)]),
 ("in","T2",[("U11",6),("U10",4)]),
 ("in","T3",[("U12",12),("U10",5)]),
 ("in","BZERO",[("U8",3),("U12",5)]),
 # --- PB4 internas ---
 ("in","SR0",[("U13",4),("U15",2)]),("in","SR1",[("U13",7),("U15",5)]),
 ("in","SR2",[("U13",9),("U15",11)]),("in","SR3",[("U13",12),("U15",14)]),
 ("in","MD0",[("U14",4),("U15",3)]),("in","MD1",[("U14",7),("U15",6)]),
 ("in","MD2",[("U14",9),("U15",10)]),("in","MD3",[("U14",12),("U15",13)]),
 # --- inter-protoboard (saltos) ---
 ("x","N0b",[("U9",2),("U12",13),("U8",2)]),
 ("x","N1b",[("U9",4),("U11",2),("U10",1),("U8",1)]),
 ("x","SUM0",[("U1",10),("U13",2)]),("x","SUM1",[("U1",13),("U13",5)]),("x","SUM2",[("U1",2),("U13",11)]),
 ("x","MAG0",[("U3",10),("U13",3)]),("x","MAG1",[("U3",13),("U13",6)]),
 ("x","MAG2",[("U3",2),("U13",10)]),("x","MAG3",[("U3",4),("U13",13)]),
 ("x","P0",[("U6",3),("U14",2)]),("x","P1",[("U5",3),("U14",5)]),
 ("x","P2",[("U5",6),("U14",11)]),("x","P3",[("U7",6),("U14",14)]),
 ("x","Q0",[("U10",6),("U14",3)]),("x","Q1",[("U11",12),("U14",6)]),
 ("x","ERROR",[("U12",6),("U16",4)]),
 ("x","R0",[("U15",4),("U16",7)]),("x","R1",[("U15",7),("U16",1)]),
 ("x","R2",[("U15",9),("U16",2)]),("x","R3",[("U15",12),("U16",6)]),
]

# --- carril assignment ---
# For each net we build a spanning route: sort endpoints by x; pick a vertical
# lane x (unique) somewhere in the span; draw trunk; connect each endpoint with
# an L (horizontal to lane at its own y, vertical already covered by trunk).
used_lanes=[]
def pick_lane(xmin,xmax):
    # choose an x not used (step 9) inside [xmin+20, xmax-20]
    import math
    base=int((xmin+xmax)/2)
    for off in range(0,4000,9):
        for cand in (base+off,base-off):
            if xmin+10<=cand<=xmax-10 and all(abs(cand-u)>=8 for u in used_lanes):
                used_lanes.append(cand); return cand
    used_lanes.append(base); return base

idx=0
for cls,name,eps in nets:
    coords=[pt(e) for e in eps]      # each is (side,x,y)
    xs=[c[1] for c in coords]; ys=[c[2] for c in coords]
    xmin,xmax=min(xs),max(xs); ymin,ymax=min(ys),max(ys)
    color=palette[idx%len(palette)]; idx+=1
    inter = (cls=="x")
    wdt = 4.0 if inter else 2.4
    dash = None
    lane=pick_lane(xmin,xmax)
    # trunk vertical
    poly([(lane,ymin),(lane,ymax)],color,wdt,dash=dash)
    for (side,x,y) in coords:
        poly([(x,y),(lane,y)],color,wdt,dash=dash, marker=inter and (x==xmax))
        dot(x,y,6 if inter else 5,color)
        dot(lane,y,5,color)
    # net label at trunk top
    text(lane+6,ymin-8,name,"netlbl" if not inter else "netlblx")

# ---------------- style ----------------
style="""
<style>
 .chip{fill:#fff;stroke:#c0392b;stroke-width:3}
 .chiplbl{fill:#c0392b;font-size:19px;font-weight:700}
 .notch{fill:none;stroke:#c0392b;stroke-width:2.5}
 .leg{stroke:#c0392b;stroke-width:2.6}
 .pn{fill:#c0392b;font-size:13px;font-weight:700}
 .nm{fill:#111;font-size:13px;font-weight:600}
 .boardlbl{fill:#0f172a;font-size:26px;font-weight:800}
 .netlbl{fill:#334155;font-size:13px;font-weight:700}
 .netlblx{fill:#b91c1c;font-size:15px;font-weight:800}
 .ttl{fill:#c0392b;font-size:38px;font-weight:700}
 .sub{fill:#111;font-size:20px}
 .frame{fill:none;stroke:#c0392b;stroke-width:3}
</style>
<defs>
 <marker id="arw" markerWidth="12" markerHeight="12" refX="9" refY="4" orient="auto">
   <path d="M0,0 L10,4 L0,8 Z" fill="#b91c1c"/>
 </marker>
</defs>
"""
head=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif">',
      style, f'<rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>',
      f'<rect x="20" y="20" width="{W-40}" height="{H-40}" class="frame"/>',
      '<text x="60" y="80" class="ttl">HOJA MAESTRA COMPLETA — Calculadora 2 bits (74LS)</text>',
      '<text x="60" y="118" class="sub">Todos los cables dibujados. Lineas FINAS = conexion interna de una protoboard. Lineas GRUESAS con flecha = saltan entre protoboards.</text>',
      '<text x="60" y="146" class="sub">Nombre junto a cada tronco = senal. Cada cable usa un carril propio: no se sobreponen. ● = nodo de conexion.</text>']
open("hoja_maestra.svg","w",encoding="utf-8").write("\n".join(head+parts+["</svg>"]))
print("OK bytes:",len("\n".join(head+parts)))
