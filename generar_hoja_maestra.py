#!/usr/bin/env python3
"""
Genera 'hoja_maestra.svg': UNA hoja gigante con los 16 CI de la calculadora
2 bits (74LS) y TODO el cableado dibujado con lineas (no etiquetas).

Enfoque para que sea legible al hacer zoom:
- Lienzo grande (vectorial => zoom nitido).
- Chips distribuidos por columnas segun el flujo: entradas -> aritmetica -> mux -> display.
- Cada red (net) se rutea por un "canal" horizontal propio (una coordenada Y reservada),
  bajando/subiendo en vertical hacia cada pin. Asi las lineas no se enciman al azar.
- Punto (nodo) relleno donde un cable se CONECTA a un pin o a otro cable.
"""

import html

W, H = 5200, 3400

# ---------- helpers de dibujo ----------
parts = []
def rect(x, y, w, h, **kw):
    a = " ".join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {a}/>')
def line(x1, y1, x2, y2, cls):
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}"/>')
def poly(pts, cls):
    p = " ".join(f"{x},{y}" for x, y in pts)
    parts.append(f'<polyline points="{p}" class="{cls}" fill="none"/>')
def dot(x, y, r=7, fill="#16a34a"):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
def text(x, y, s, cls, anchor="start"):
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>')

# ---------- modelo de chip ----------
# Un chip DIP se dibuja como caja. pins = dict: numero -> (lado, nombre)
# lado 'L' o 'R'. Devolvemos coordenadas de la punta de cada pin (donde sale el cable).
class Chip:
    def __init__(self, ref, name, x, y, pin_h=46, body_w=230):
        self.ref = ref; self.name = name; self.x = x; self.y = y
        self.pin_h = pin_h; self.body_w = body_w
        self.left = []   # list of (pinnum, pinname)
        self.right = []  # list of (pinnum, pinname)
        self.coords = {} # pinnum -> (xtip, y)
    def set_pins(self, left, right):
        self.left = left; self.right = right
    def height(self):
        return max(len(self.left), len(self.right)) * self.pin_h + 40
    def draw(self):
        h = self.height()
        rect(self.x, self.y, self.body_w, h, **{"class": "chip"})
        text(self.x + self.body_w/2, self.y - 14, f"{self.ref} — {self.name}",
             "chiplbl", "middle")
        # notch
        cx = self.x + self.body_w/2
        parts.append(f'<path d="M{cx-14} {self.y} a14 14 0 0 0 28 0" class="notch"/>')
        # left pins
        for i, (num, nm) in enumerate(self.left):
            py = self.y + 34 + i*self.pin_h
            line(self.x-40, py, self.x, py, "pinleg")
            text(self.x-34, py-6, str(num), "pinnum")
            text(self.x+8, py+5, nm, "pinname")
            self.coords[num] = (self.x-40, py)
        # right pins
        for i, (num, nm) in enumerate(self.right):
            py = self.y + 34 + i*self.pin_h
            line(self.x+self.body_w, py, self.x+self.body_w+40, py, "pinleg")
            text(self.x+self.body_w+34, py-6, str(num), "pinnum", "end")
            text(self.x+self.body_w-8, py+5, nm, "pinname", "end")
            self.coords[num] = (self.x+self.body_w+40, py)
    def pin(self, num):
        return self.coords[num]

chips = {}
def add_chip(ref, name, x, y, left, right, **kw):
    c = Chip(ref, name, x, y, **kw)
    c.set_pins(left, right)
    chips[ref] = c
    return c

# =====================================================================
# DEFINICION DE LOS 16 CHIPS (pinout fisico DIP real)
# =====================================================================
# --- 74LS283 pinout (L:1..8 top->down, R:16..9 top->down) ---
def p283(ref, name, x, y, lnames, rnames):
    # lnames/rnames: dict pinnum->display name
    left = [(1,lnames.get(1,"B4")),(2,lnames.get(2,"S3")),(3,lnames.get(3,"A4")),
            (4,lnames.get(4,"S4")),(5,lnames.get(5,"C4")),(6,lnames.get(6,"C0")),
            (7,lnames.get(7,"B1")),(8,lnames.get(8,"GND"))]
    right= [(16,rnames.get(16,"VCC")),(15,rnames.get(15,"B3")),(14,rnames.get(14,"A3")),
            (13,rnames.get(13,"S2")),(12,rnames.get(12,"A2")),(11,rnames.get(11,"B2")),
            (10,rnames.get(10,"S1")),(9,rnames.get(9,"A1"))]
    return add_chip(ref,name,x,y,left,right)

# --- 14-pin quad gate (86/08/32): L 1,2,4,5,9,10,12,13 ; R 3,6,8,11 + VCC14/GND7 ---
def p14quad(ref,name,x,y,ln,rn):
    left=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(4,ln.get(4,"2A")),(5,ln.get(5,"2B")),
          (9,ln.get(9,"3A")),(10,ln.get(10,"3B")),(12,ln.get(12,"4A")),(13,ln.get(13,"4B"))]
    right=[(3,rn.get(3,"1Y")),(6,rn.get(6,"2Y")),(8,rn.get(8,"3Y")),(11,rn.get(11,"4Y")),
           (14,"VCC"),(7,"GND")]
    return add_chip(ref,name,x,y,left,right)

# --- 74LS04 hex inverter ---
def p04(ref,name,x,y,ln,rn):
    left=[(1,ln.get(1,"1A")),(3,ln.get(3,"2A")),(5,ln.get(5,"3A")),
          (9,ln.get(9,"4A")),(11,ln.get(11,"5A")),(13,ln.get(13,"6A"))]
    right=[(2,rn.get(2,"1Y")),(4,rn.get(4,"2Y")),(6,rn.get(6,"3Y")),
           (8,rn.get(8,"4Y")),(10,rn.get(10,"5Y")),(12,rn.get(12,"6Y")),
           (14,"VCC"),(7,"GND")]
    return add_chip(ref,name,x,y,left,right)

# --- 74LS11 triple 3-in AND ---
def p11(ref,name,x,y,ln,rn):
    left=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(13,ln.get(13,"1C")),
          (3,ln.get(3,"2A")),(4,ln.get(4,"2B")),(5,ln.get(5,"2C"))]
    right=[(12,rn.get(12,"1Y")),(6,rn.get(6,"2Y")),(8,rn.get(8,"3Y")),
           (9,rn.get(9,"3A")),(10,rn.get(10,"3B")),(11,rn.get(11,"3C")),
           (14,"VCC"),(7,"GND")]
    return add_chip(ref,name,x,y,left,right)

# --- 74LS157 quad mux ---
def p157(ref,name,x,y,ln,rn):
    left=[(1,ln.get(1,"S")),(2,ln.get(2,"1A")),(3,ln.get(3,"1B")),(4,ln.get(4,"1Y")),
          (5,ln.get(5,"2A")),(6,ln.get(6,"2B")),(7,ln.get(7,"2Y")),(8,"GND")]
    right=[(16,"VCC"),(15,rn.get(15,"/G")),(14,rn.get(14,"4A")),(13,rn.get(13,"4B")),
           (12,rn.get(12,"4Y")),(11,rn.get(11,"3A")),(10,rn.get(10,"3B")),(9,rn.get(9,"3Y"))]
    return add_chip(ref,name,x,y,left,right)

# --- 74LS47 ---
def p47(ref,name,x,y,ln,rn):
    left=[(1,ln.get(1,"B")),(2,ln.get(2,"C")),(3,ln.get(3,"LT")),(4,ln.get(4,"BI/RBO")),
          (5,ln.get(5,"RBI")),(6,ln.get(6,"D")),(7,ln.get(7,"A")),(8,"GND")]
    right=[(16,"VCC"),(15,rn.get(15,"a")),(14,rn.get(14,"b")),(13,rn.get(13,"c")),
           (12,rn.get(12,"d")),(11,rn.get(11,"e")),(10,rn.get(10,"f")),(9,rn.get(9,"g"))]
    return add_chip(ref,name,x,y,left,right)

# ---- layout columns ----
# Col A x=350 (entradas), B x=900 (suma/resta), C x=1700 (xor/inv), D x=2500 (mult/div),
# E x=3400 (mux), F x=4300 (display)
p283("U1","74LS283 SUMA",900,260,
     {7:"B1=B0"},{10:"S1=SUM0",13:"S2=SUM1",2:"S3=SUM2",12:"A2=A1",9:"A1=A0",11:"B2=B1"})
p283("U2","74LS283 RESTA-1",900,900,
     {7:"B1=N0"},{10:"S1=D0",13:"S2=D1",2:"S3=D2",4:"S4=D3",12:"A2=A1",9:"A1=A0",11:"B2=N1",5:"C4"})
p14quad("U4","74LS86 XOR(resta)",1700,900,
     {1:"D0",2:"NEG",4:"D1",5:"NEG",9:"D2",10:"NEG",12:"D3",13:"NEG"},
     {3:"1Y=X0",6:"2Y=X1",8:"3Y=X2",11:"4Y=X3"})
p283("U3","74LS283 RESTA-2",2500,900,
     {6:"C0=NEG"},{10:"S1=MAG0",13:"S2=MAG1",2:"S3=MAG2",4:"S4=MAG3",12:"A2=X1",9:"A1=X0",14:"A3=X2",3:"A4=X3"})
p04("U9","74LS04 NOT",350,1650,
    {1:"B0",3:"B1",5:"C4(U2)"},{2:"N0",4:"N1",6:"NEG"})
p14quad("U6","74LS08 AND(mult)",2500,260,
     {1:"A0",2:"B0",4:"A1",5:"B0",9:"A0",10:"B1",12:"A1",13:"B1"},
     {3:"T0=P0",6:"X",8:"Y",11:"Z"})
p14quad("U5","74LS86 XOR(mult)",3100,260,
     {1:"X",2:"Y",4:"Z",5:"C1"},{3:"1Y=P1",6:"2Y=P2"})
p14quad("U7","74LS08 AND(mult2)",3100,560,
     {1:"X",2:"Y",4:"Z",5:"C1"},{3:"1Y=C1",6:"2Y=P3"})
p11("U11","74LS11 AND3(div)",2500,1700,
    {1:"A1",2:"N1",13:"B0",3:"A0",4:"B0",5:"T1"},{12:"1Y=Q1",6:"2Y=T2"})
p11("U12","74LS11 AND3(div2)",2500,2150,
    {1:"A1",2:"B1",13:"N0",3:"S1",4:"S0",5:"BZERO"},{12:"1Y=T3",6:"2Y=ERROR"})
p14quad("U10","74LS32 OR(div)",3100,1700,
     {1:"N1",2:"A1",4:"T2",5:"T3"},{3:"1Y=T1",6:"2Y=Q0"})
p14quad("U8","74LS08 AND(bzero)",3100,2050,
     {1:"N1",2:"N0"},{3:"1Y=BZERO"})
p157("U13","74LS157 SUMA/RESTA",3700,500,
     {1:"S=S0",2:"1A=SUM0",3:"1B=MAG0",4:"1Y=SR0",5:"2A=SUM1",6:"2B=MAG1",7:"2Y=SR1"},
     {15:"/G=GND",14:"4A=0",13:"4B=MAG3",12:"4Y=SR3",11:"3A=SUM2",10:"3B=MAG2",9:"3Y=SR2"})
p157("U14","74LS157 MULT/DIV",3700,1300,
     {1:"S=S0",2:"1A=MUL0",3:"1B=Q0",4:"1Y=MD0",5:"2A=MUL1",6:"2B=Q1",7:"2Y=MD1"},
     {15:"/G=GND",14:"4A=MUL3",13:"4B=0",12:"4Y=MD3",11:"3A=MUL2",10:"3B=0",9:"3Y=MD2"})
p157("U15","74LS157 FINAL",4300,900,
     {1:"S=S1",2:"1A=SR0",3:"1B=MD0",4:"1Y=R0",5:"2A=SR1",6:"2B=MD1",7:"2Y=R1"},
     {15:"/G=GND",14:"4A=SR3",13:"4B=MD3",12:"4Y=R3",11:"3A=SR2",10:"3B=MD2",9:"3Y=R2"})
p47("U16","74LS47 DISPLAY",4300,1700,
    {7:"A=R0",1:"B=R1",2:"C=R2",6:"D=R3",3:"LT=+5",5:"RBI=+5",4:"BI=ERR_N"},
    {15:"a",14:"b",13:"c",12:"d",11:"e",10:"f",9:"g"})

# =====================================================================
# estilos + draw chips
# =====================================================================
style = """
<style>
 .bg{fill:#ffffff}
 .frame{fill:none;stroke:#c0392b;stroke-width:3}
 .chip{fill:#fff;stroke:#c0392b;stroke-width:3}
 .chiplbl{fill:#c0392b;font-size:20px;font-weight:700}
 .notch{fill:none;stroke:#c0392b;stroke-width:2.5}
 .pinleg{stroke:#c0392b;stroke-width:2.5}
 .pinnum{fill:#c0392b;font-size:15px;font-weight:700}
 .pinname{fill:#111;font-size:15px;font-weight:600}
 .w{stroke:#16a34a;stroke-width:2.2;fill:none}
 .ttl{fill:#c0392b;font-size:40px;font-weight:700}
 .sub{fill:#111;font-size:22px}
 .note{fill:#475569;font-size:18px}
</style>
"""

# =====================================================================
# WIRING: each net -> list of (chip, pin). Route via a reserved Y channel.
# =====================================================================
nets = {
 # operandos (desde switches, representados como fuente en col A)
 "A0": [("SRC","A0"),("U1",9),("U2",9),("U6",1),("U6",9),("U11",3)],
 "A1": [("SRC","A1"),("U1",12),("U2",12),("U6",4),("U6",12),("U11",1),("U12",1),("U10",2)],
 "B0": [("SRC","B0"),("U1",7),("U9",1),("U6",2),("U6",5),("U11",13),("U11",4)],
 "B1": [("SRC","B1"),("U1",11),("U9",3),("U6",10),("U6",13),("U12",2)],
 "S0": [("SRC","S0"),("U13",1),("U14",1),("U12",4)],
 "S1": [("SRC","S1"),("U15",1),("U12",3)],
 # suma salidas
 "SUM0":[("U1",10),("U13",2)],
 "SUM1":[("U1",13),("U13",5)],
 "SUM2":[("U1",2),("U13",11)],
 # resta
 "N0":[("U9",2),("U2",7),("U12",13)],
 "N1":[("U9",4),("U2",11),("U11",2),("U10",1),("U8",1)],
 "C4U2":[("U2",5),("U9",5)],
 "NEG":[("U9",6),("U4",2),("U4",5),("U4",10),("U4",13),("U3",6)],
 "D0":[("U2",10),("U4",1)],
 "D1":[("U2",13),("U4",4)],
 "D2":[("U2",2),("U4",9)],
 "D3":[("U2",4),("U4",12)],
 "X0":[("U4",3),("U3",9)],
 "X1":[("U4",6),("U3",12)],
 "X2":[("U4",8),("U3",14)],
 "X3":[("U4",11),("U3",3)],
 "MAG0":[("U3",10),("U13",3)],
 "MAG1":[("U3",13),("U13",6)],
 "MAG2":[("U3",2),("U13",10)],
 "MAG3":[("U3",4),("U13",13)],
 # mult
 "MX":[("U6",6),("U5",1),("U7",1)],
 "MY":[("U6",8),("U5",2),("U7",2)],
 "MZ":[("U6",11),("U5",4),("U7",4)],
 "C1":[("U7",3),("U5",5),("U7",5)],
 "P0":[("U6",3),("U14",2)],
 "P1":[("U5",3),("U14",5)],
 "P2":[("U5",6),("U14",11)],
 "P3":[("U7",6),("U14",14)],
 # div
 "T1":[("U10",3),("U11",5)],
 "T2":[("U11",6),("U10",4)],
 "T3":[("U12",12),("U10",5)],
 "BZERO":[("U8",3),("U12",5)],
 "Q0":[("U10",6),("U14",3)],
 "Q1":[("U11",12),("U14",6)],
 # mux intermedios
 "SR0":[("U13",4),("U15",2)],
 "SR1":[("U13",7),("U15",5)],
 "SR2":[("U13",9),("U15",11)],
 "SR3":[("U13",12),("U15",14)],
 "MD0":[("U14",4),("U15",3)],
 "MD1":[("U14",7),("U15",6)],
 "MD2":[("U14",9),("U15",10)],
 "MD3":[("U14",12),("U15",13)],
 # salida a display
 "R0":[("U15",4),("U16",7)],
 "R1":[("U15",7),("U16",1)],
 "R2":[("U15",9),("U16",2)],
 "R3":[("U15",12),("U16",6)],
}

# fuente de operandos (switches) en columna A
SRC_X = 300
SRC_Y = {"A0":300,"A1":360,"B0":420,"B1":480,"S0":560,"S1":620}
def src_coord(nm):
    return (SRC_X, SRC_Y[nm])

# draw chips first
for c in chips.values():
    c.draw()

# draw switches/sources
for nm,(x,y) in [(k,src_coord(k)) for k in SRC_Y]:
    rect(x-80, y-16, 60, 32, **{"class":"chip"})
    text(x-110, y+6, nm, "pinname", "end")
    line(x-20, y, x, y, "w")
    dot(x, y, 7, "#1d4ed8" if nm in ("S0","S1") else "#16a34a")
text(SRC_X-150, SRC_Y["A0"]-50, "SWITCHES (con +5V y 10k a GND)", "sub")

# route nets using vertical gutters BETWEEN chip columns, so wires travel in the
# empty vertical corridors and do not cross over chip bodies.
def coord(node):
    ch, pin = node
    if ch=="SRC":
        return src_coord(pin)
    return chips[ch].pin(pin)

# vertical gutter x-positions (empty corridors between chip columns)
gutters = [700, 1480, 2280, 2980, 3520, 4120, 4720]
def nearest_gutter(x, used):
    # pick a gutter near x, offset slightly if already used to avoid overlap
    g = min(gutters, key=lambda gg: abs(gg-x))
    off = used.get(g, 0)
    used[g] = off + 1
    return g + (off % 6)*7 - 15

gutter_use = {}
palette = ["#16a34a","#0ea5e9","#9333ea","#e11d48","#059669","#d97706","#2563eb","#db2777"]

ordered = list(nets.keys())
for i, net in enumerate(ordered):
    pts = [coord(n) for n in nets[net]]
    col = palette[i % len(palette)]
    # sort points left->right
    pts = sorted(pts, key=lambda p: p[0])
    # choose a routing gutter near the middle of the span
    midx = (pts[0][0] + pts[-1][0]) / 2
    gx = nearest_gutter(midx, gutter_use)
    # a horizontal "comb" trunk at a y slightly above the topmost pin span is messy;
    # instead: route each pin horizontally to gutter gx, then a single vertical trunk
    ys = [p[1] for p in pts]
    ytop, ybot = min(ys), max(ys)
    # vertical trunk in gutter
    parts.append(f'<line x1="{gx}" y1="{ytop}" x2="{gx}" y2="{ybot}" stroke="{col}" stroke-width="2.4"/>')
    for (px, py) in pts:
        parts.append(f'<line x1="{px}" y1="{py}" x2="{gx}" y2="{py}" stroke="{col}" stroke-width="2.4"/>')
        dot(px, py, 6, col)         # node at pin
        dot(gx, py, 5, col)         # node where it meets the trunk
    # small net label near trunk top
    text(gx+6, ytop-8, net, "pinnum")

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif">',
       style,
       f'<rect x="0" y="0" width="{W}" height="{H}" class="bg"/>',
       f'<rect x="20" y="20" width="{W-40}" height="{H-40}" class="frame"/>',
       '<text x="60" y="90" class="ttl">HOJA MAESTRA — Calculadora 2 bits (74LS) — 16 CI, cableado completo</text>',
       '<text x="60" y="130" class="sub">Vectorial: haz zoom sin perder nitidez. Lineas verdes = conexiones. ● = nodo. Abajo: canales de ruteo por red (nombre a la izquierda de cada canal).</text>',
       '<text x="60" y="162" class="note">Pinout fisico DIP real. VCC y GND de cada chip van a los rieles de +5V/GND (no dibujados aqui para no saturar; ver hojas individuales).</text>'
       ]
svg += parts
svg.append("</svg>")
open("hoja_maestra.svg","w",encoding="utf-8").write("\n".join(svg))
print("hoja_maestra.svg generada:", len("\n".join(svg)), "bytes; nets:", len(nets))
