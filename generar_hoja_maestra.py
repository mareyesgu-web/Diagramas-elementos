#!/usr/bin/env python3
"""
hoja_maestra.svg : vista de conjunto de la calculadora 2 bits (74LS),
organizada POR PROTOBOARDS. 16 CI, cableado con lineas.

Claves para legibilidad (lo que fallaba antes):
- Chips agrupados en 5 recuadros = 5 protoboards. Cables cortos dentro de cada caja.
- Conexiones DENTRO de una protoboard: se dibujan con carril propio, sin encimar.
- Conexiones ENTRE protoboards: se listan como "puertos" con nombre en el borde de
  cada caja (no se cruzan lineas largas por todo el lienzo; cada puerto dice a que
  protoboard/pin va). Asi se entiende que integrados van juntos y que cables saltan.
"""
import html

W, H = 4200, 3200
parts=[]
def rect(x,y,w,h,**kw):
    a=" ".join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {a}/>')
def line(x1,y1,x2,y2,color="#16a34a",wdt=2.4):
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{wdt}" fill="none"/>')
def path(pts,color,wdt=2.4):
    d="M"+" L".join(f"{x} {y}" for x,y in pts)
    parts.append(f'<path d="{d}" stroke="{color}" stroke-width="{wdt}" fill="none"/>')
def dot(x,y,r=6,fill="#16a34a"):
    parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
def text(x,y,s,cls,anchor="start"):
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{html.escape(s)}</text>')

class Chip:
    def __init__(self,ref,name,x,y,left,right,pin_h=42,bw=250):
        self.ref,self.name,self.x,self.y=ref,name,x,y
        self.left,self.right,self.pin_h,self.bw=left,right,pin_h,bw
        self.coords={}
    def height(self): return max(len(self.left),len(self.right))*self.pin_h+36
    def draw(self):
        h=self.height()
        rect(self.x,self.y,self.bw,h,**{"class":"chip"})
        text(self.x+self.bw/2,self.y-12,f"{self.ref} — {self.name}","chiplbl","middle")
        cx=self.x+self.bw/2
        parts.append(f'<path d="M{cx-13} {self.y} a13 13 0 0 0 26 0" class="notch"/>')
        for i,(num,nm) in enumerate(self.left):
            py=self.y+30+i*self.pin_h
            line(self.x-34,py,self.x,py,"#c0392b",2.4)
            text(self.x-30,py-5,str(num),"pinnum"); text(self.x+7,py+5,nm,"pinname")
            self.coords[num]=(self.x-34,py)
        for i,(num,nm) in enumerate(self.right):
            py=self.y+30+i*self.pin_h
            line(self.x+self.bw,py,self.x+self.bw+34,py,"#c0392b",2.4)
            text(self.x+self.bw+30,py-5,str(num),"pinnum","end"); text(self.x+self.bw-7,py+5,nm,"pinname","end")
            self.coords[num]=(self.x+self.bw+34,py)
    def pin(self,n): return self.coords[n]

chips={}
def C(ref,name,x,y,left,right,**kw):
    c=Chip(ref,name,x,y,left,right,**kw); chips[ref]=c; return c

# pinout builders ------------------------------------------------------
def L283(ln,rn):
    left=[(1,ln.get(1,"B4")),(2,ln.get(2,"Σ3")),(3,ln.get(3,"A4")),(4,ln.get(4,"Σ4")),
          (5,ln.get(5,"C4")),(6,ln.get(6,"C0")),(7,ln.get(7,"B1")),(8,"GND")]
    right=[(16,"VCC"),(15,rn.get(15,"B3")),(14,rn.get(14,"A3")),(13,rn.get(13,"Σ2")),
           (12,rn.get(12,"A2")),(11,rn.get(11,"B2")),(10,rn.get(10,"Σ1")),(9,rn.get(9,"A1"))]
    return left,right
def Lquad(ln,rn):
    left=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(4,ln.get(4,"2A")),(5,ln.get(5,"2B")),
          (9,ln.get(9,"3A")),(10,ln.get(10,"3B")),(12,ln.get(12,"4A")),(13,ln.get(13,"4B"))]
    right=[(3,rn.get(3,"1Y")),(6,rn.get(6,"2Y")),(8,rn.get(8,"3Y")),(11,rn.get(11,"4Y")),(14,"VCC"),(7,"GND")]
    return left,right
def L04(ln,rn):
    left=[(1,ln.get(1,"1A")),(3,ln.get(3,"2A")),(5,ln.get(5,"3A")),(9,ln.get(9,"4A")),(11,ln.get(11,"5A")),(13,ln.get(13,"6A"))]
    right=[(2,rn.get(2,"1Y")),(4,rn.get(4,"2Y")),(6,rn.get(6,"3Y")),(8,rn.get(8,"4Y")),(10,rn.get(10,"5Y")),(12,rn.get(12,"6Y")),(14,"VCC"),(7,"GND")]
    return left,right
def L11(ln,rn):
    left=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(13,ln.get(13,"1C")),(3,ln.get(3,"2A")),(4,ln.get(4,"2B")),(5,ln.get(5,"2C"))]
    right=[(12,rn.get(12,"1Y")),(6,rn.get(6,"2Y")),(8,"3Y"),(9,"3A"),(10,"3B"),(11,"3C"),(14,"VCC"),(7,"GND")]
    return left,right
def L157(ln,rn):
    left=[(1,ln.get(1,"S")),(2,ln.get(2,"1A")),(3,ln.get(3,"1B")),(4,ln.get(4,"1Y")),(5,ln.get(5,"2A")),(6,ln.get(6,"2B")),(7,ln.get(7,"2Y")),(8,"GND")]
    right=[(16,"VCC"),(15,rn.get(15,"/G")),(14,rn.get(14,"4A")),(13,rn.get(13,"4B")),(12,rn.get(12,"4Y")),(11,rn.get(11,"3A")),(10,rn.get(10,"3B")),(9,rn.get(9,"3Y"))]
    return left,right
def L47(ln,rn):
    left=[(1,ln.get(1,"B")),(2,ln.get(2,"C")),(3,ln.get(3,"LT")),(4,ln.get(4,"BI/RBO")),(5,ln.get(5,"RBI")),(6,ln.get(6,"D")),(7,ln.get(7,"A")),(8,"GND")]
    right=[(16,"VCC"),(15,"a"),(14,"b"),(13,"c"),(12,"d"),(11,"e"),(10,"f"),(9,"g")]
    return left,right

# =====================================================================
# 5 PROTOBOARDS (recuadros). Posiciones de cada caja y chips dentro.
# =====================================================================
boards=[
 ("PROTOBOARD 1 — RESTA",   80, 250, 1180, 1500, "#fde68a"),
 ("PROTOBOARD 2 — SUMA + MULTIPLICACION", 1340, 250, 1180, 1500, "#bfdbfe"),
 ("PROTOBOARD 3 — DIVISION", 80, 1850, 1180, 1200, "#bbf7d0"),
 ("PROTOBOARD 4 — MULTIPLEXORES", 1340, 1850, 760, 1200, "#e9d5ff"),
 ("PROTOBOARD 5 — DISPLAY",  2200, 1850, 680, 1200, "#fecaca"),
]
for title,bx,by,bw,bh,col in boards:
    rect(bx,by,bw,bh,fill=col,opacity="0.25",stroke="#334155",stroke_width="2",rx="14")
    text(bx+16,by+32,title,"boardlbl")

# place chips (positions chosen with space for internal wiring) -------
l,r=L283({7:"B1=B0"},{10:"Σ1=SUM0",13:"Σ2=SUM1",2:"Σ3=SUM2",12:"A2=A1",9:"A1=A0",11:"B2=B1"})
C("U1","283 SUMA",1480,320,l,r)
l,r=Lquad({1:"A0",2:"B0",4:"A1",5:"B0",9:"A0",10:"B1",12:"A1",13:"B1"},{3:"T0=P0",6:"X",8:"Y",11:"Z"})
C("U6","08 MUL",1480,1000,l,r)
l,r=Lquad({1:"X",2:"Y",4:"Z",5:"C1"},{3:"P1",6:"P2"})
C("U5","86 MUL",2050,900,l,r)
l,r=Lquad({1:"X",2:"Y",4:"Z",5:"C1"},{3:"C1",6:"P3"})
C("U7","08 MUL2",2050,1300,l,r)

l,r=L283({7:"B1=N0"},{10:"Σ1=D0",13:"Σ2=D1",2:"Σ3=D2",4:"Σ4=D3",12:"A2=A1",9:"A1=A0",11:"B2=N1",5:"C4"})
C("U2","283 RESTA1",220,320,l,r)
l,r=Lquad({1:"D0",2:"NEG",4:"D1",5:"NEG",9:"D2",10:"NEG",12:"D3",13:"NEG"},{3:"X0",6:"X1",8:"X2",11:"X3"})
C("U4","86 RESTA",700,900,l,r)
l,r=L283({6:"C0=NEG"},{10:"Σ1=MAG0",13:"Σ2=MAG1",2:"Σ3=MAG2",4:"Σ4=MAG3",12:"A2=X1",9:"A1=X0",14:"A3=X2",3:"A4=X3"})
C("U3","283 RESTA2",220,1050,l,r)
l,r=L04({1:"B0",3:"B1",5:"C4"},{2:"N0",4:"N1",6:"NEG"})
C("U9","04 NOT",700,320,l,r,pin_h=40)

l,r=L11({1:"A1",2:"N1",13:"B0",3:"A0",4:"B0",5:"T1"},{12:"Q1",6:"T2"})
C("U11","11 DIV",220,1920,l,r)
l,r=L11({1:"A1",2:"B1",13:"N0",3:"S1",4:"S0",5:"BZERO"},{12:"T3",6:"ERROR"})
C("U12","11 DIV2",220,2480,l,r)
l,r=Lquad({1:"N1",2:"A1",4:"T2",5:"T3"},{3:"T1",6:"Q0"})
C("U10","32 DIV",700,1920,l,r)
l,r=Lquad({1:"N1",2:"N0"},{3:"BZERO"})
C("U8","08 BZERO",700,2380,l,r)

l,r=L157({1:"S=S0",2:"SUM0",3:"MAG0",4:"SR0",5:"SUM1",6:"MAG1",7:"SR1"},{15:"/G=G",14:"0",13:"MAG3",12:"SR3",11:"SUM2",10:"MAG2",9:"SR2"})
C("U13","157 S/R",1400,1920,l,r,bw=240)
l,r=L157({1:"S=S0",2:"MUL0",3:"Q0",4:"MD0",5:"MUL1",6:"Q1",7:"MD1"},{15:"/G=G",14:"MUL3",13:"0",12:"MD3",11:"MUL2",10:"0",9:"MD2"})
C("U14","157 M/D",1400,2500,l,r,bw=240,pin_h=36)
l,r=L157({1:"S=S1",2:"SR0",3:"MD0",4:"R0",5:"SR1",6:"MD1",7:"R1"},{15:"/G=G",14:"SR3",13:"MD3",12:"R3",11:"SR2",10:"MD2",9:"R2"})
C("U15","157 FINAL",1820,1920,l,r,bw=240)

l,r=L47({7:"A=R0",1:"B=R1",2:"C=R2",6:"D=R3",3:"LT=+5",5:"RBI=+5",4:"BI=ERR_N"},{})
C("U16","47 DISPLAY",2300,1920,l,r,bw=250)

for c in chips.values(): c.draw()

# =====================================================================
# WIRING INTERNO (dentro de cada protoboard) con carriles propios
# =====================================================================
palette=["#16a34a","#0ea5e9","#9333ea","#dc2626","#d97706","#0891b2","#be185d","#4d7c0f"]
def coord(ch,pin): return chips[ch].pin(pin)

# internal nets: (chipA,pinA,chipB,pinB)  -> same board
internal=[
 # RESTA board
 ("U9",6,"U4",2),("U9",6,"U4",5),("U9",6,"U4",10),("U9",6,"U4",13),("U9",6,"U3",6),
 ("U2",10,"U4",1),("U2",13,"U4",4),("U2",2,"U4",9),("U2",4,"U4",12),
 ("U4",3,"U3",9),("U4",6,"U3",12),("U4",8,"U3",14),("U4",11,"U3",3),
 ("U2",5,"U9",5),
 # MULT board
 ("U6",6,"U5",1),("U6",8,"U5",2),("U6",11,"U5",4),("U7",3,"U5",5),
 ("U6",6,"U7",1),("U6",8,"U7",2),("U6",11,"U7",4),("U7",3,"U7",5),
 # DIV board
 ("U10",3,"U11",5),("U11",6,"U10",4),("U12",12,"U10",5),("U8",3,"U12",5),
 # MUX board
 ("U13",4,"U15",2),("U13",7,"U15",5),("U13",9,"U15",11),("U13",12,"U15",14),
 ("U14",4,"U15",3),("U14",7,"U15",6),("U14",9,"U15",10),("U14",12,"U15",13),
 # display board
 ("U15",4,"U16",7),("U15",7,"U16",1),("U15",9,"U16",2),("U15",12,"U16",6),
]

# route each internal net: horizontal out to a per-net vertical lane, then to target.
# lane x assigned per source chip cluster, incremented to avoid overlap.
lane_counter={}
def route(ca,pa,cb,pb,color):
    (x1,y1)=coord(ca,pa); (x2,y2)=coord(cb,pb)
    # choose a vertical lane between the two x's
    midx=(x1+x2)/2
    key=round(midx/60)
    off=lane_counter.get(key,0); lane_counter[key]=off+1
    lane=midx+(off%7)*14-42
    path([(x1,y1),(lane,y1),(lane,y2),(x2,y2)],color)
    dot(x1,y1,5,color); dot(x2,y2,5,color)

for i,(ca,pa,cb,pb) in enumerate(internal):
    route(ca,pa,cb,pb,palette[i%len(palette)])

# =====================================================================
# PUERTOS inter-protoboard: etiquetas en el borde (no lineas largas)
# =====================================================================
ports=[
 # (board_index, y, "texto")
 (0,1620,"→ PB2: N0,N1 (de U9)   → PB3: N0,N1   → PB4: MAG0-3 (de U3)"),
 (0,1660,"← PB2: A0,A1,B0,B1 (switches)   ← PB2: C4 interno"),
 (1,1620,"→ PB4: SUM0-2 (U1)   → PB4: P0-P3 (mult)"),
 (1,1660,"← switches A0,A1,B0,B1"),
 (2,2980,"→ PB4: Q0 (U10), Q1 (U11)   → PB5: ERROR (U12)   ← switches A,B,S"),
 (3,2980,"← PB1: MAG · ← PB2: SUM,MULT · ← PB3: Q0,Q1 · → PB5: R0-R3"),
 (4,2980,"← PB4: R0-R3   ← PB3: ERROR→ERROR_N"),
]
for bi,yy,txt in ports:
    title,bx,by,bw,bh,col=boards[bi]
    text(bx+16,yy,txt,"port")

# leyenda + rails note
style="""
<style>
 .bg{fill:#fff}
 .frame{fill:none;stroke:#c0392b;stroke-width:3}
 .chip{fill:#fff;stroke:#c0392b;stroke-width:3}
 .chiplbl{fill:#c0392b;font-size:18px;font-weight:700}
 .notch{fill:none;stroke:#c0392b;stroke-width:2.5}
 .pinnum{fill:#c0392b;font-size:13px;font-weight:700}
 .pinname{fill:#111;font-size:13px;font-weight:600}
 .boardlbl{fill:#0f172a;font-size:24px;font-weight:800}
 .port{fill:#1d4ed8;font-size:17px;font-weight:700}
 .ttl{fill:#c0392b;font-size:36px;font-weight:700}
 .sub{fill:#111;font-size:20px}
</style>
"""
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Arial, sans-serif">',
     style, f'<rect x="0" y="0" width="{W}" height="{H}" class="bg"/>',
     f'<rect x="20" y="20" width="{W-40}" height="{H-40}" class="frame"/>',
     '<text x="60" y="80" class="ttl">HOJA MAESTRA POR PROTOBOARDS — Calculadora 2 bits (74LS)</text>',
     '<text x="60" y="118" class="sub">Cada recuadro = una protoboard. Lineas de colores = conexiones internas (cables cortos). En azul, los PUERTOS: senales que saltan a otra protoboard.</text>',
     '<text x="60" y="146" class="sub">VCC(+5V) y GND de cada chip van a los rieles de su protoboard. Rieles de +5V y GND se puentean entre las 5 protoboards (GND comun).</text>']
svg+=parts; svg.append("</svg>")
open("hoja_maestra.svg","w",encoding="utf-8").write("\n".join(svg))
print("OK, bytes:",len("\n".join(svg)))
