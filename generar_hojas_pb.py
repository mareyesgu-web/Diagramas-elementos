#!/usr/bin/env python3
"""
Genera 5 hojas, una por protoboard (pb1..pb5).
Estilo hibrido:
- Cables dibujados para conexiones INTERNAS de la protoboard (con carriles, sin solapar).
- Señales que SALTAN a otra protoboard: se representan como ETIQUETA en un "puerto"
  (una patita corta con texto "→ PBx pin" o "← origen"), no como linea larga.
- Pinout fisico DIP real (orden de patillas como en el chip). Pines sin usar: se marcan
  con numero pero sin cable (o se indican a GND/+5V segun el diseño).

Pinouts verificados:
 74LS283  L:1..8 (B4,Σ3,A4,Σ4,C4,C0,B1,GND)  R:16..9 (VCC,B3,A3,Σ2,A2,B2,Σ1,A1)
 74LS08/86/32 L:1,2,4,5,9,10,12,13  R:3,6,8,11,VCC14,GND7
 74LS04   L:1,3,5,9,11,13  R:2,4,6,8,10,12,VCC14,GND7
 74LS11   L:1,2,3,4,5,6,7  R:14,13,12,11,10,9,8   (fisico: pines 1-7 izq, 8-14 der)
 74LS157  L:1..8  R:16..9
 74LS47   L:1..8 (B,C,LT,BI/RBO,RBI,D,A,GND) R:16..9 (VCC,a,b,c,d,e,f,g)
"""
import html

def build(title, chips, int_nets, ports, extras=None, W=1500, H=1050, content_floor=0):
    parts=[]
    _glossary=[]            # filled in later with the lines to show
    content_bottom=[max(320, content_floor)]  # lowest y used (incl. manual floor for extras)
    def rect(x,y,w,h,**k):
        a=" ".join(f'{kk.replace("_","-")}="{vv}"' for kk,vv in k.items())
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {a}/>')
    def linep(pts,color,wd):
        d="M"+" L".join(f"{x} {y}" for x,y in pts)
        parts.append(f'<path d="{d}" stroke="{color}" stroke-width="{wd}" fill="none"/>')
    def dot(x,y,r,f): parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}"/>')
    def txt(x,y,s,cls,an="start"): parts.append(f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{an}">{html.escape(s)}</text>')

    coords={}
    def pinlabel(nm, x, py, align):
        # nm like "B1=B0": left part = nombre fisico del pin del chip,
        #                   right part = SEÑAL que conectas (destacada).
        # Render: SEÑAL en negro + [pin] en gris pequeno. Sin "=".
        if "=" in nm:
            pinnm, sig = nm.split("=",1)
            if align=="start":
                txt(x, py+5, sig, "nm")
                txt(x+len(sig)*7+6, py+5, f"[{pinnm}]", "pinref")
            else:
                txt(x, py+5, f"[{pinnm}]", "pinref", "end")
                txt(x-len(pinnm)*6-14, py+5, sig, "nm", "end")
        else:
            txt(x, py+5, nm, "nm", align)
    def draw_chip(ref,name,x,y,left,right,ph=42,bw=240):
        h=max(len(left),len(right))*ph+36
        content_bottom[0]=max(content_bottom[0], y+h)
        rect(x,y,bw,h,**{"class":"chip"})
        txt(x+bw/2,y-12,f"{ref} {name}","chiplbl","middle")
        cx=x+bw/2
        parts.append(f'<path d="M{cx-12} {y} a12 12 0 0 0 24 0" class="notch"/>')
        for i,(n,nm) in enumerate(left):
            py=y+30+i*ph
            parts.append(f'<line x1="{x-34}" y1="{py}" x2="{x}" y2="{py}" class="leg"/>')
            txt(x-30,py-5,str(n),"pn"); pinlabel(nm, x+7, py, "start")
            coords[(ref,n)]=(x-34,py)
        for i,(n,nm) in enumerate(right):
            py=y+30+i*ph
            parts.append(f'<line x1="{x+bw}" y1="{py}" x2="{x+bw+34}" y2="{py}" class="leg"/>')
            txt(x+bw+30,py-5,str(n),"pn","end"); pinlabel(nm, x+bw-7, py, "end")
            coords[(ref,n)]=(x+bw+34,py)

    for c in chips: draw_chip(*c)

    # internal wiring with unique vertical lanes
    palette=["#16a34a","#0ea5e9","#9333ea","#dc2626","#ca8a04","#0891b2","#be185d","#4d7c0f","#7c3aed","#059669","#2563eb","#db2777"]
    used=[]
    def lane(xmin,xmax):
        base=int((xmin+xmax)/2)
        for off in range(0,3000,8):
            for cand in (base+off,base-off):
                if xmin+8<=cand<=xmax-8 and all(abs(cand-u)>=7 for u in used):
                    used.append(cand); return cand
        used.append(base); return base
    for i,(nm,eps) in enumerate(int_nets):
        pts=[coords[e] for e in eps]
        col=palette[i%len(palette)]
        xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
        lx=lane(min(xs),max(xs))
        linep([(lx,min(ys)),(lx,max(ys))],col,2.6)
        for (px,py) in pts:
            linep([(px,py),(lx,py)],col,2.6); dot(px,py,5,col); dot(lx,py,4,col)
        txt(lx+5,min(ys)-7,nm,"netlbl")

    # ports (etiquetas de salto) : (ref, pin, "texto", dir)  dir 'in'/'out'
    # Entradas (in): etiqueta VERDE con caja, pegada al pin, texto completo.
    # Salidas (out): etiqueta ROJA con caja. Se dibuja un stub corto + recuadro con el texto.
    for (ref,pin,label,d) in ports:
        x,y=coords[(ref,pin)]
        goleft = (x < 760)
        col = "#047857" if d=="in" else "#b91c1c"
        stub = 40
        ex = x-stub if goleft else x+stub
        linep([(x,y),(ex,y)],col,3.4)
        dot(x,y,6,col)
        arrow = "◄" if d=="in" else "►"
        full = f"{arrow} {label}"
        # background box sized to text (approx 7.2px/char at 13px font)
        tw = int(len(full)*7.4)+16
        bx = ex-tw if goleft else ex
        rect(bx, y-13, tw, 26, fill="#ffffff", stroke=col, stroke_width="1.6", rx="5")
        txt(bx+8, y+5, full, "portin" if d=="in" else "portout")

    if extras: extras(parts, rect, linep, dot, txt, coords)

    # --- glosario de señales externas (abajo a la derecha) ---
    glos = {
      "N0":"N0 = NOT B0 (viene del 74LS04 en PB1)",
      "N1":"N1 = NOT B1 (viene del 74LS04 en PB1)",
      "NEG":"NEG = NOT C4 (signo de la resta, PB1)",
      "MAG":"MAG0..3 = magnitud |A-B| (de PB1)",
      "SUM":"SUM0..2 = resultado de la suma (PB2)",
      "P0":"P0..P3 = resultado de la multiplicacion (PB2)",
      "Q0":"Q0,Q1 = cociente de la division (PB3)",
      "ERROR":"ERROR = division entre cero (PB3)",
      "R0":"R0..R3 = resultado final (de los MUX, PB4)",
      "S0":"S0,S1 = selectores de operacion (switches)",
      "A0":"A0,A1,B0,B1 = operandos (switches, pull-down 10k)",
    }
    # decide which glossary lines to show, based on the first token of each port label
    used=set()
    for (ref,pin,label,d) in ports:
        tok=label.split()[0]            # e.g. "N1", "MAG0", "A0", "+5V"
        tokbase=tok.rstrip("0123456789")  # "N", "MAG", "A"
        for k in glos:
            kb=k.rstrip("0123456789")
            if tok==k or tokbase==kb:
                used.add(k)
    show=[glos[k] for k in glos if k in used]
    # The glossary is drawn LATER (after we know the true content bottom), in its own
    # reserved band below everything. We return the needed info via closure variables.
    _glossary[:] = show

    style="""
    <style>
     .chip{fill:#fff;stroke:#c0392b;stroke-width:2.6}
     .chiplbl{fill:#c0392b;font-size:15px;font-weight:700}
     .notch{fill:none;stroke:#c0392b;stroke-width:2.2}
     .leg{stroke:#c0392b;stroke-width:2.4}
     .pn{fill:#c0392b;font-size:11px;font-weight:700}
     .nm{fill:#111;font-size:11px;font-weight:600}
     .netlbl{fill:#334155;font-size:11px;font-weight:700}
     .pinref{fill:#94a3b8;font-size:9px;font-weight:600}
     .portin{fill:#047857;font-size:13px;font-weight:700}
     .portout{fill:#b91c1c;font-size:13px;font-weight:700}
     .ttl{fill:#c0392b;font-size:19px;font-weight:700}
     .sub{fill:#111;font-size:12px}
     .glos{fill:#334155;font-size:13px}
     .glostt{fill:#0f172a;font-size:14px;font-weight:700}
     .frame{fill:none;stroke:#c0392b;stroke-width:2}
    </style>
    """
    # --- draw glossary in its OWN band, below all chips (no overlap) ---
    show=_glossary
    gloss_h = 34 + 22*len(show) if show else 0
    gy = content_bottom[0] + 70          # clear gap under the lowest chip
    finalH = max(H, gy + gloss_h + 40)   # grow canvas so nothing is cut off
    if show:
        boxw = 640
        rect(30, gy-26, boxw, gloss_h, fill="#f8fafc", stroke="#94a3b8", stroke_width="1.5", rx="8")
        txt(46, gy-4, "Que significa cada senal que entra/sale:", "glostt")
        for i,ln in enumerate(show):
            txt(46, gy+22+i*22, "• "+ln, "glos")

    head=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{finalH}" viewBox="0 0 {W} {finalH}" font-family="Arial, sans-serif">',
          style, f'<rect x="0" y="0" width="{W}" height="{finalH}" fill="#fff"/>',
          f'<rect x="20" y="20" width="{W-40}" height="{finalH-40}" class="frame"/>',
          f'<text x="40" y="52" class="ttl">{html.escape(title)}</text>',
          '<text x="40" y="74" class="sub">Cables = conexiones internas (no se solapan). ◄/► con texto = señal que SALTA a/desde otra protoboard. Pinout fisico real.</text>',
          '<text x="40" y="92" class="sub">En cada patilla, el texto en NEGRO es la senal que debes conectar; el [texto gris] es el nombre interno de ese pin segun el datasheet.</text>']
    return "\n".join(head+parts+["</svg>"])

# ---------- pinout name helpers ----------
def P283(ln,rn):
    L=[(1,ln.get(1,"B4")),(2,ln.get(2,"Σ3")),(3,ln.get(3,"A4")),(4,ln.get(4,"Σ4")),(5,ln.get(5,"C4")),(6,ln.get(6,"C0")),(7,ln.get(7,"B1")),(8,"GND")]
    R=[(16,"VCC"),(15,rn.get(15,"B3")),(14,rn.get(14,"A3")),(13,rn.get(13,"Σ2")),(12,rn.get(12,"A2")),(11,rn.get(11,"B2")),(10,rn.get(10,"Σ1")),(9,rn.get(9,"A1"))]
    return L,R
def Pq(ln,rn,g="AND"):
    L=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(4,ln.get(4,"2A")),(5,ln.get(5,"2B")),(9,ln.get(9,"3A")),(10,ln.get(10,"3B")),(12,ln.get(12,"4A")),(13,ln.get(13,"4B"))]
    R=[(3,rn.get(3,"1Y")),(6,rn.get(6,"2Y")),(8,rn.get(8,"3Y")),(11,rn.get(11,"4Y")),(14,"VCC"),(7,"GND")]
    return L,R
def P04(ln,rn):
    L=[(1,ln.get(1,"1A")),(3,ln.get(3,"2A")),(5,ln.get(5,"3A")),(9,ln.get(9,"4A")),(11,ln.get(11,"5A")),(13,ln.get(13,"6A"))]
    R=[(2,rn.get(2,"1Y")),(4,rn.get(4,"2Y")),(6,rn.get(6,"3Y")),(8,rn.get(8,"4Y")),(10,rn.get(10,"5Y")),(12,rn.get(12,"6Y")),(14,"VCC"),(7,"GND")]
    return L,R
def P11(ln,rn):
    # PHYSICAL order: left pins 1-7 top->down, right pins 14-8 top->down
    L=[(1,ln.get(1,"1A")),(2,ln.get(2,"1B")),(3,ln.get(3,"2A")),(4,ln.get(4,"2B")),(5,ln.get(5,"2C")),(6,rn.get(6,"2Y")),(7,"GND")]
    R=[(14,"VCC"),(13,ln.get(13,"1C")),(12,rn.get(12,"1Y")),(11,ln.get(11,"3C")),(10,ln.get(10,"3B")),(9,ln.get(9,"3A")),(8,rn.get(8,"3Y"))]
    return L,R
def P157(ln,rn):
    L=[(1,ln.get(1,"S")),(2,ln.get(2,"1A")),(3,ln.get(3,"1B")),(4,ln.get(4,"1Y")),(5,ln.get(5,"2A")),(6,ln.get(6,"2B")),(7,ln.get(7,"2Y")),(8,"GND")]
    R=[(16,"VCC"),(15,rn.get(15,"/G")),(14,rn.get(14,"4A")),(13,rn.get(13,"4B")),(12,rn.get(12,"4Y")),(11,rn.get(11,"3A")),(10,rn.get(10,"3B")),(9,rn.get(9,"3Y"))]
    return L,R
def P47(ln):
    L=[(1,ln.get(1,"B")),(2,ln.get(2,"C")),(3,ln.get(3,"LT")),(4,ln.get(4,"BI/RBO")),(5,ln.get(5,"RBI")),(6,ln.get(6,"D")),(7,ln.get(7,"A")),(8,"GND")]
    R=[(16,"VCC"),(15,"a"),(14,"b"),(13,"c"),(12,"d"),(11,"e"),(10,"f"),(9,"g")]
    return L,R

# =====================================================================
# PB1 RESTA : U2(283), U4(86), U3(283), U9(04)
# =====================================================================
l9,r9=P04({1:"B0",3:"B1",5:"C4"},{2:"N0",4:"N1",6:"NEG"})
l2,r2=P283({7:"B1=N0"},{10:"Σ1=D0",13:"Σ2=D1",2:"Σ3=D2",4:"Σ4=D3",12:"A2=A1",9:"A1=A0",11:"B2=N1",5:"C4"})
l4,r4=Pq({1:"D0",2:"NEG",4:"D1",5:"NEG",9:"D2",10:"NEG",12:"D3",13:"NEG"},{3:"X0",6:"X1",8:"X2",11:"X3"})
l3,r3=P283({6:"C0=NEG"},{10:"Σ1=MAG0",13:"Σ2=MAG1",2:"Σ3=MAG2",4:"Σ4=MAG3",12:"A2=X1",9:"A1=X0",14:"A3=X2",3:"A4=X3"})
pb1=build("PROTOBOARD 1 — RESTA |A−B|",
  [("U9","04",150,160,l9,r9,40),
   ("U2","283 R1",620,120,l2,r2),
   ("U4","86 R",150,560,l4,r4),
   ("U3","283 R2",700,560,l3,r3)],
  int_nets=[
    ("N0",[("U9",2),("U2",7)]),
    ("N1",[("U9",4),("U2",11)]),
    ("C4",[("U2",5),("U9",5)]),
    ("D0",[("U2",10),("U4",1)]),("D1",[("U2",13),("U4",4)]),
    ("D2",[("U2",2),("U4",9)]),("D3",[("U2",4),("U4",12)]),
    ("NEG",[("U9",6),("U4",2),("U4",5),("U4",10),("U4",13),("U3",6)]),
    ("X0",[("U4",3),("U3",9)]),("X1",[("U4",6),("U3",12)]),
    ("X2",[("U4",8),("U3",14)]),("X3",[("U4",11),("U3",3)]),
  ],
  ports=[
    ("U9",1,"B0 (switch)","in"),("U9",3,"B1 (switch)","in"),
    ("U2",9,"A0 (switch)","in"),("U2",12,"A1 (switch)","in"),
    ("U9",2,"N0 → PB3","out"),("U9",4,"N1 → PB3","out"),
    ("U3",10,"MAG0 → PB4 U13 p3","out"),("U3",13,"MAG1 → PB4 U13 p6","out"),
    ("U3",2,"MAG2 → PB4 U13 p10","out"),("U3",4,"MAG3 → PB4 U13 p13","out"),
    ("U9",6,"NEG → PB5 (LED signo)","out"),
  ])

# =====================================================================
# PB2 SUMA+MULT : U1(283), U6(08), U5(86), U7(08)
# =====================================================================
l1,r1=P283({7:"B1=B0"},{10:"Σ1=SUM0",13:"Σ2=SUM1",2:"Σ3=SUM2",12:"A2=A1",9:"A1=A0",11:"B2=B1"})
l6,r6=Pq({1:"A0",2:"B0",4:"A1",5:"B0",9:"A0",10:"B1",12:"A1",13:"B1"},{3:"T0=P0",6:"X",8:"Y",11:"Z"})
l5,r5=Pq({1:"X",2:"Y",4:"Z",5:"C1"},{3:"P1",6:"P2"})
l7,r7=Pq({1:"X",2:"Y",4:"Z",5:"C1"},{3:"C1",6:"P3"})
pb2=build("PROTOBOARD 2 — SUMA + MULTIPLICACION",
  [("U1","283 SUMA",150,140,l1,r1),
   ("U6","08 M (productos)",150,640,l6,r6),
   ("U5","86 M (sumas P1,P2)",820,560,l5,r5),
   ("U7","08 M2 (C1,P3)",820,1120,l7,r7)],
  int_nets=[
    # U6 (derecha) alimenta a U5 (arriba-izq) y U7 (abajo-izq); C1 de U7 vuelve a U5.
    ("X",[("U6",6),("U5",1),("U7",1)]),
    ("Y",[("U6",8),("U5",2),("U7",2)]),
    ("Z",[("U6",11),("U5",4),("U7",4)]),
    ("C1",[("U7",3),("U5",5),("U7",5)]),
  ],
  ports=[
    ("U1",9,"A0 (switch)","in"),("U1",12,"A1 (switch)","in"),
    ("U1",7,"B0 (switch)","in"),("U1",11,"B1 (switch)","in"),
    ("U6",1,"A0 (switch)","in"),("U6",2,"B0 (switch)","in"),
    ("U6",4,"A1 (switch)","in"),("U6",5,"B0 (switch)","in"),
    ("U6",9,"A0 (switch)","in"),("U6",10,"B1 (switch)","in"),
    ("U6",12,"A1 (switch)","in"),("U6",13,"B1 (switch)","in"),
    ("U1",10,"SUM0 → PB4 U13 p2","out"),("U1",13,"SUM1 → PB4 U13 p5","out"),("U1",2,"SUM2 → PB4 U13 p11","out"),
    ("U6",3,"P0 → PB4 U14 p2","out"),("U5",3,"P1 → PB4 U14 p5","out"),
    ("U5",6,"P2 → PB4 U14 p11","out"),("U7",6,"P3 → PB4 U14 p14","out"),
  ])

# =====================================================================
# PB3 DIVISION : U11(11), U12(11), U10(32), U8(08)
# =====================================================================
l11,r11=P11({1:"A1",2:"N1",13:"B0",3:"A0",4:"B0",5:"T1"},{12:"Q1",6:"T2"})
l12,r12=P11({1:"A1",2:"B1",13:"N0",3:"S1",4:"S0",5:"BZERO"},{12:"T3",6:"ERROR"})
l10,r10=Pq({1:"N1",2:"A1",4:"T2",5:"T3"},{3:"T1",6:"Q0"})
l8,r8=Pq({1:"N1",2:"N0"},{3:"BZERO"})
pb3=build("PROTOBOARD 3 — DIVISION A÷B (cociente)",
  [("U11","11 D",150,150,l11,r11),
   ("U12","11 D2",150,580,l12,r12),
   ("U10","32 D",760,150,l10,r10),
   ("U8","08 BZ",760,620,l8,r8)],
  int_nets=[
    ("T1",[("U10",3),("U11",5)]),
    ("T2",[("U11",6),("U10",4)]),
    ("T3",[("U12",12),("U10",5)]),
    ("BZERO",[("U8",3),("U12",5)]),
  ],
  ports=[
    ("U11",1,"A1 (switch)","in"),("U11",2,"N1 ← PB1","in"),("U11",13,"B0 (switch)","in"),
    ("U11",3,"A0 (switch)","in"),("U11",4,"B0 (switch)","in"),
    ("U12",1,"A1 (switch)","in"),("U12",2,"B1 (switch)","in"),("U12",13,"N0 ← PB1","in"),
    ("U12",3,"S1 (switch)","in"),("U12",4,"S0 (switch)","in"),
    ("U8",1,"N1 ← PB1","in"),("U8",2,"N0 ← PB1","in"),
    ("U11",12,"Q1 → PB4 U14 p6","out"),("U10",6,"Q0 → PB4 U14 p3","out"),
    ("U12",6,"ERROR → PB5","out"),
  ])

# =====================================================================
# PB4 MUX : U13,U14,U15 (157)
# =====================================================================
l13,r13=P157({1:"S=S0",2:"SUM0",3:"MAG0",4:"SR0",5:"SUM1",6:"MAG1",7:"SR1"},{15:"/G=GND",14:"0=GND",13:"MAG3",12:"SR3",11:"SUM2",10:"MAG2",9:"SR2"})
l14,r14=P157({1:"S=S0",2:"P0",3:"Q0",4:"MD0",5:"P1",6:"Q1",7:"MD1"},{15:"/G=GND",14:"P3",13:"0=GND",12:"MD3",11:"P2",10:"0=GND",9:"MD2"})
l15,r15=P157({1:"S=S1",2:"SR0",3:"MD0",4:"R0",5:"SR1",6:"MD1",7:"R1"},{15:"/G=GND",14:"SR3",13:"MD3",12:"R3",11:"SR2",10:"MD2",9:"R2"})
pb4=build("PROTOBOARD 4 — MULTIPLEXORES (3× 74LS157)",
  [("U13","157 S/R",150,150,l13,r13),
   ("U14","157 M/D",150,620,l14,r14,36),
   ("U15","157 FINAL",760,360,l15,r15)],
  int_nets=[
    ("SR0",[("U13",4),("U15",2)]),("SR1",[("U13",7),("U15",5)]),
    ("SR2",[("U13",9),("U15",11)]),("SR3",[("U13",12),("U15",14)]),
    ("MD0",[("U14",4),("U15",3)]),("MD1",[("U14",7),("U15",6)]),
    ("MD2",[("U14",9),("U15",10)]),("MD3",[("U14",12),("U15",13)]),
  ],
  ports=[
    ("U13",2,"SUM0 ← PB2","in"),("U13",5,"SUM1 ← PB2","in"),("U13",11,"SUM2 ← PB2","in"),
    ("U13",3,"MAG0 ← PB1","in"),("U13",6,"MAG1 ← PB1","in"),("U13",10,"MAG2 ← PB1","in"),("U13",13,"MAG3 ← PB1","in"),
    ("U13",1,"S0 (switch)","in"),("U14",1,"S0 (switch)","in"),("U15",1,"S1 (switch)","in"),
    ("U14",2,"P0 ← PB2","in"),("U14",5,"P1 ← PB2","in"),("U14",11,"P2 ← PB2","in"),("U14",14,"P3 ← PB2","in"),
    ("U14",3,"Q0 ← PB3","in"),("U14",6,"Q1 ← PB3","in"),
    ("U15",4,"R0 → PB5 U16 p7","out"),("U15",7,"R1 → PB5 U16 p1","out"),
    ("U15",9,"R2 → PB5 U16 p2","out"),("U15",12,"R3 → PB5 U16 p6","out"),
  ])

# =====================================================================
# PB5 DISPLAY : U16(47) + LEDs + display
# =====================================================================
l16,r16=P47({7:"A=R0",1:"B=R1",2:"C=R2",6:"D=R3",3:"LT=+5",5:"RBI=+5",4:"BI=ERR_N"})
def pb5_extras(parts,rect,linep,dot,txt,coords):
    # resistors from segments to display + display glyph + LEDs
    segpins=[(15,"a"),(14,"b"),(13,"c"),(12,"d"),(11,"e"),(10,"f"),(9,"g")]
    for (n,nm) in segpins:
        x,y=coords[("U16",n)]
        linep([(x,y),(x+60,y)],"#16a34a",2.4)
        rect(x+60,y-8,30,16,fill="#fff",stroke="#111")
        linep([(x+90,y),(x+150,y)],"#16a34a",2.4)
        txt(x+170,y+5,f"seg {nm}","sub")
    txt(coords[("U16",15)][0]+60, coords[("U16",15)][1]-18,"R 330-470Ω c/u","sub")
    # display glyph
    rect(1120,180,260,380,fill="#fff",stroke="#111",stroke_width="2",rx="10")
    txt(1250,165,"DISPLAY (anodo comun → +5V)","sub","middle")
    for (x1,y1,x2,y2) in [(1160,240,1340,240),(1150,250,1150,360),(1350,250,1350,360),
                          (1160,370,1340,370),(1150,380,1150,490),(1350,380,1350,490),(1160,500,1340,500)]:
        parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#dc2626" stroke-width="10" stroke-linecap="round"/>')
    # LEDs
    txt(900,640,"LED ERROR:  +5V → R330 → LED → ERR_N","sub")
    dot(1180,633,10,"#dc2626")
    txt(900,680,"LED SIGNO −: +5V → R330 → LED → NEG_N","sub")
    dot(1180,673,10,"#f59e0b")
    txt(900,730,"Genera ERR_N y NEG_N con inversores libres del U9 (04, en PB1) o un 04 extra aqui.","sub")
pb5=build("PROTOBOARD 5 — DISPLAY (74LS47) + LEDs",
  [("U16","47",150,160,l16,r16,44,260)],
  int_nets=[],
  ports=[
    ("U16",7,"R0 ← PB4 U15 p4","in"),("U16",1,"R1 ← PB4 U15 p7","in"),
    ("U16",2,"R2 ← PB4 U15 p9","in"),("U16",6,"R3 ← PB4 U15 p12","in"),
    ("U16",4,"ERR_N ← (NOT ERROR, de PB3)","in"),
    ("U16",3,"+5V","in"),("U16",5,"+5V","in"),
  ],
  extras=pb5_extras, W=1600, content_floor=760)

for fn,svg in [("pb1_resta.svg",pb1),("pb2_suma_mult.svg",pb2),("pb3_division.svg",pb3),
               ("pb4_mux.svg",pb4),("pb5_display.svg",pb5)]:
    open(fn,"w",encoding="utf-8").write(svg)
    print("escrito",fn)
