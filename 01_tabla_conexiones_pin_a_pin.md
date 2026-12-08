# Calculadora Digital 2 bits (74LS) — Tabla de conexiones pin a pin

> **Verificado:** La lógica del diseño pasó la simulación exhaustiva (64/64 casos
> correctos). Este documento traduce esa lógica a conexiones físicas.
>
> **AVISO SOBRE PINES (según tu propia especificación):** Los números de pin aquí
> listados corresponden a los pinouts **estándar DIP** de la familia 74LS, que son
> comunes a todos los fabricantes (TI, ON Semi, Fairchild, Motorola) para estos
> encapsulados. Aun así, **contrasta cada chip contra el datasheet impreso en tu
> integrado físico** antes de montar. Donde haya cualquier duda, la señal está
> identificada también por su **nombre lógico**, no solo por número.

---

## 0. Convenciones

- Nivel alto `+5V` = **H** ; nivel bajo `GND` = **L**.
- Todos los chips: **VCC** y **GND** según su tabla; **100 nF cerámico** entre VCC y GND junto a CADA chip.
- Buses de datos se escriben LSB→MSB: `R[3:0] = R3 R2 R1 R0`.
- `*_N` significa señal **activa en bajo** (negada).

---

## 1. Inventario de integrados (16 en total)

| Ref | Chip | Función | DIP | VCC | GND |
|-----|------|---------|-----|-----|-----|
| U1  | 74LS283 | Sumador (SUMA) | 16 | 16 | 8 |
| U2  | 74LS283 | Resta etapa 1 (A + ~B + 1) | 16 | 16 | 8 |
| U3  | 74LS283 | Resta etapa 2 (magnitud) | 16 | 16 | 8 |
| U4  | 74LS86  | XOR: inversión B (resta) + magnitud | 14 | 14 | 7 |
| U5  | 74LS86  | XOR: sumas del multiplicador | 14 | 14 | 7 |
| U6  | 74LS08  | AND: productos parciales mult | 14 | 14 | 7 |
| U7  | 74LS08  | AND: acarreos mult + apoyo | 14 | 14 | 7 |
| U8  | 74LS08  | AND: bloque división | 14 | 14 | 7 |
| U9  | 74LS04  | Inversores (NOT B0,B1 / NEG / ERROR_N / NEGATIVE_N) | 14 | 14 | 7 |
| U10 | 74LS32  | OR: bloque división | 14 | 14 | 7 |
| U11 | 74LS11  | AND de 3 entradas: división | 14 | 14 | 7 |
| U12 | 74LS11  | AND de 3 entradas: división/error | 14 | 14 | 7 |
| U13 | 74LS157 | MUX suma/resta → SR | 16 | 16 | 8 |
| U14 | 74LS157 | MUX mult/div → MD | 16 | 16 | 8 |
| U15 | 74LS157 | MUX final SR/MD → R | 16 | 16 | 8 |
| U16 | 74LS47  | Decodificador BCD→7seg (ánodo común) | 16 | 16 | 8 |

> **Nota:** Tu spec pedía 3×74LS08 y 2×74LS11 (los puse como U6–U8 y U11–U12).
> El reparto exacto de compuertas sueltas puede ajustarse al montar; lo importante
> es que **ninguna entrada no usada quede flotante** (fíjala a L o H).

---

## 2. Pinouts de referencia (estándar DIP — verificar contra tu chip)

### 74LS283 — Sumador 4 bits
```
 1  B4      16 VCC
 2  Σ3      15 B3
 3  A4      14 A3
 4  Σ4      13 Σ2
 5  C4      12 A2
 6  C0      11 B2
 7  B1      10 A1      (ojo: numeración interna 1..4 = bits LSB..MSB)
 8  GND      9 Σ1
```
Equivalencia con tu notación (A1..A4 del chip, LSB=A1):
- A1=pin10, A2=pin12, A3=pin14, A4=pin3
- B1=pin7,  B2=pin11, B3=pin15, B4=pin1
- Σ1=pin9,  Σ2=pin13, Σ3=pin2,  Σ4=pin4
- C0=pin6 (carry in), C4=pin5 (carry out)

### 74LS157 — Quad MUX 2:1 (salida NO invertida — ¡no 74LS158!)
```
 1  SEL(S)  16 VCC
 2  1a(I0a) 15 /G (enable, activo L)
 3  1b(I1a) 14 4a
 4  1Y      13 4b
 5  2a      12 4Y
 6  2b      11 3a
 7  2Y      10 3b
 8  GND      9 3Y
```
Canales (según tu tabla): C1:2/3/4 · C2:5/6/7 · C3:11/10/9 · C4:14/13/12
(A=pin a, B=pin b, Y=salida)

### 74LS47 — BCD→7seg, salidas activas en bajo (ánodo común)
```
 1  B       16 VCC
 2  C       15 a
 3  LT      14 b
 4  BI/RBO  13 c
 5  RBI     12 d
 6  D       11 e
 7  A       10 f
 8  GND      9 g
```
Entradas BCD: A=pin7, B=pin1, C=pin2, D=pin6
Control: LT=pin3, RBI=pin5, BI/RBO=pin4
Salidas seg: a=15, b=14, c=13, d=12, e=11, f=10, g=9

### 74LS86 (XOR), 74LS08 (AND), 74LS32 (OR) — quad 2-input, DIP-14
```
 1 1A   2 1B   3 1Y   4 2A   5 2B   6 2Y   7 GND
14 VCC 13 4B  12 4A  11 4Y  10 3B   9 3A   8 3Y
```

### 74LS04 (Hex inverter), DIP-14
```
 1 1A  2 1Y  3 2A  4 2Y  5 3A  6 3Y  7 GND
14 VCC 13 6A 12 6Y 11 5A 10 5Y  9 4A  8 4Y
```

### 74LS11 (Triple AND 3-input), DIP-14
```
 1 1A   2 1B   3 2A   4 2B   5 2C   6 2Y   7 GND
14 VCC 13 1C  12 1Y  11 3C  10 3B   9 3A   8 3Y
```

---

## 3. Bloque de ENTRADAS (interruptores + pull-down)

6 interruptores. Cada uno: un polo a **+5V**, el nodo de señal a una **R de 10 kΩ a GND**.

| Señal | Interruptor | Pull-down | Va hacia |
|-------|-------------|-----------|----------|
| A1 | SW_A1 → +5V | 10k a GND | SUMA, RESTA, MULT, DIV |
| A0 | SW_A0 → +5V | 10k a GND | SUMA, RESTA, MULT, DIV |
| B1 | SW_B1 → +5V | 10k a GND | SUMA, RESTA, MULT, DIV + (NOT en U9) |
| B0 | SW_B0 → +5V | 10k a GND | SUMA, RESTA, MULT, DIV + (NOT en U9) |
| S1 | SW_S1 → +5V | 10k a GND | U15 SEL(p1), bloque error, LED signo |
| S0 | SW_S0 → +5V | 10k a GND | U13 SEL(p1), U14 SEL(p1), error, LED signo |

---

## 4. Señales complementadas compartidas (74LS04 = U9)

| Salida | = NOT de | Usada en |
|--------|----------|----------|
| N0  = NOT B0 | B0  | DIV (Q1, T3, BZERO) |
| N1  = NOT B1 | B1  | DIV (Q1, T1, BZERO) |
| NEG | NOT C4(U2) | XOR magnitud (U4), C0 de U3, LED signo |
| ERROR_N | NOT ERROR | U16 pin4 (BI/RBO), LED error |
| NEGATIVE_N | NOT NEGATIVE | LED signo (activo bajo) |

> Comparte estas inversiones (no re-invertir la misma señal). U9 tiene 6
> inversores: N0, N1, NEG, ERROR_N, NEGATIVE_N = 5 usados; el 6º queda libre
> → su entrada (pin 13) a GND.

---

## 5. BLOQUE SUMA (U1 = 74LS283)

| Pin U1 | Señal lógica | Conexión |
|--------|--------------|----------|
| A1 (10) | A0 | desde SW_A0 |
| A2 (12) | A1 | desde SW_A1 |
| A3 (14) | L | GND |
| A4 (3)  | L | GND |
| B1 (7)  | B0 | desde SW_B0 |
| B2 (11) | B1 | desde SW_B1 |
| B3 (15) | L | GND |
| B4 (1)  | L | GND |
| C0 (6)  | L | GND |
| Σ1 (9)  | SUM0 → | U13 canal1 A (pin2) |
| Σ2 (13) | SUM1 → | U13 canal2 A (pin5) |
| Σ3 (2)  | SUM2 → | U13 canal3 A (pin11) |
| Σ4 (4)  | (no usado) | dejar libre; SUM3 se fuerza a L |
| SUM3 | L | U13 canal4 A (pin14) ← a GND |

---

## 6. BLOQUE RESTA (U2, U3 = 74LS283 ; U4 = 74LS86 ; U9 = 74LS04)

### Etapa 1 — U2: A + NOT(B) + 1
| Pin U2 | Señal | Conexión |
|--------|-------|----------|
| A1 (10) | A0 | SW_A0 |
| A2 (12) | A1 | SW_A1 |
| A3 (14) | L | GND |
| A4 (3)  | L | GND |
| B1 (7)  | NOT B0 | U4 XOR1 (ver nota) |
| B2 (11) | NOT B1 | U4 XOR2 |
| B3 (15) | H | +5V |
| B4 (1)  | H | +5V |
| C0 (6)  | H | +5V |
| Σ1 (9)  | D0 → U4 | a XOR de magnitud |
| Σ2 (13) | D1 → U4 | a XOR de magnitud |
| Σ3 (2)  | D2 → U4 | a XOR de magnitud |
| Σ4 (4)  | D3 → U4 | a XOR de magnitud |
| C4 (5)  | → NEG | a U9 inversor → NEG = NOT C4 |

> **Inversión de B para la resta:** puedes generar NOT B0 / NOT B1 con dos XOR
> de U4 usando el segundo término a H (`B XOR 1 = NOT B`), o reutilizar U9.
> Recomendado: usa U9 (74LS04) para NOT B0 y NOT B1 así liberas XOR de U4.
> En ese caso **N0=NOT B0 y N1=NOT B1 ya existen en U9** y se comparten con DIV.

### Etapa 2 — U4 (XOR magnitud) + U3 (74LS283)
XOR: `Xi = Di XOR NEG` (4 compuertas de U4 — el otro U4/U5 reparte las 8 XOR):

| XOR | Entradas | Salida |
|-----|----------|--------|
| Xa | D0, NEG | X0 → U3 A1 (pin10) |
| Xb | D1, NEG | X1 → U3 A2 (pin12) |
| Xc | D2, NEG | X2 → U3 A3 (pin14) |
| Xd | D3, NEG | X3 → U3 A4 (pin3) |

| Pin U3 | Señal | Conexión |
|--------|-------|----------|
| A1..A4 | X0..X3 | desde XOR arriba |
| B1 (7) | L | GND |
| B2 (11)| L | GND |
| B3 (15)| L | GND |
| B4 (1) | L | GND |
| C0 (6) | NEG | desde U9 |
| Σ1 (9) | MAG0 → | U13 canal1 B (pin3) |
| Σ2 (13)| MAG1 → | U13 canal2 B (pin6) |
| Σ3 (2) | MAG2 → | U13 canal3 B (pin10) |
| Σ4 (4) | MAG3 → | U13 canal4 B (pin13) |

---

## 7. BLOQUE MULTIPLICACIÓN (U6,U7 = 74LS08 ; U5 = 74LS86)

Productos parciales (AND) y sumas (XOR):

| Señal | Ecuación | Chip/compuerta |
|-------|----------|----------------|
| T0 | A0 AND B0 | U6 AND1 |
| X  | A1 AND B0 | U6 AND2 |
| Y  | A0 AND B1 | U6 AND3 |
| Z  | A1 AND B1 | U6 AND4 |
| P1 | X XOR Y   | U5 XOR1 |
| C1 | X AND Y   | U7 AND1 |
| P2 | Z XOR C1  | U5 XOR2 |
| P3 | Z AND C1  | U7 AND2 |
| P0 | = T0      | (directo) |

Salida MULT[3:0] = [P3,P2,P1,P0] →

| Bit | Señal | Conexión |
|-----|-------|----------|
| MULT0 | P0 | U14 canal1 A (pin2) |
| MULT1 | P1 | U14 canal2 A (pin5) |
| MULT2 | P2 | U14 canal3 A (pin11) |
| MULT3 | P3 | U14 canal4 A (pin14) |

---

## 8. BLOQUE DIVISIÓN (U8=74LS08, U9=74LS04, U10=74LS32, U11/U12=74LS11)

| Señal | Ecuación | Chip/compuerta |
|-------|----------|----------------|
| N0 | NOT B0 | U9 (compartido) |
| N1 | NOT B1 | U9 (compartido) |
| Q1 | A1 AND N1 AND B0 | U11 AND3-1 |
| T1 | N1 OR A1 | U10 OR1 |
| T2 | A0 AND B0 AND T1 | U11 AND3-2 |
| T3 | A1 AND B1 AND N0 | U12 AND3-1 |
| Q0 | T2 OR T3 | U10 OR2 |
| BZERO | N1 AND N0 | U8 AND1 |
| ERROR | S1 AND S0 AND BZERO | U12 AND3-2 |

Salida DIV[3:0] = [0,0,Q1,Q0] →

| Bit | Señal | Conexión |
|-----|-------|----------|
| DIV0 | Q0 | U14 canal1 B (pin3) |
| DIV1 | Q1 | U14 canal2 B (pin6) |
| DIV2 | L  | U14 canal3 B (pin10) → GND |
| DIV3 | L  | U14 canal4 B (pin13) → GND |

ERROR → U9 → **ERROR_N** → U16 pin4 (BI/RBO) + LED error.

---

## 9. MULTIPLEXORES (U13, U14, U15 = 74LS157)

**Común a los tres:** pin16=+5V, pin8=GND, pin15 (/G)=**GND** (habilitado).

### U13 — suma/resta (SEL pin1 = S0)
| Canal | A (SUM) | B (MAG) | Y (SR) |
|-------|---------|---------|--------|
| 1 | p2 SUM0 | p3 MAG0 | p4 → SR0 → U15 c1 A (p2) |
| 2 | p5 SUM1 | p6 MAG1 | p7 → SR1 → U15 c2 A (p5) |
| 3 | p11 SUM2| p10 MAG2| p9 → SR2 → U15 c3 A (p11) |
| 4 | p14 SUM3(L)| p13 MAG3| p12 → SR3 → U15 c4 A (p14) |

### U14 — mult/div (SEL pin1 = S0)
| Canal | A (MULT) | B (DIV) | Y (MD) |
|-------|----------|---------|--------|
| 1 | p2 MULT0 | p3 DIV0(Q0) | p4 → MD0 → U15 c1 B (p3) |
| 2 | p5 MULT1 | p6 DIV1(Q1) | p7 → MD1 → U15 c2 B (p6) |
| 3 | p11 MULT2| p10 DIV2(L) | p9 → MD2 → U15 c3 B (p10) |
| 4 | p14 MULT3| p13 DIV3(L) | p12 → MD3 → U15 c4 B (p13) |

### U15 — final (SEL pin1 = S1)
| Canal | A (SR) | B (MD) | Y (R) |
|-------|--------|--------|-------|
| 1 | p2 SR0 | p3 MD0 | p4 → R0 → U16 A (p7) |
| 2 | p5 SR1 | p6 MD1 | p7 → R1 → U16 B (p1) |
| 3 | p11 SR2| p10 MD2| p9 → R2 → U16 C (p2) |
| 4 | p14 SR3| p13 MD3| p12 → R3 → U16 D (p6) |

Selección final: S1=0 → SR (suma/resta) ; S1=1 → MD (mult/div). ✔ coincide con
00=suma, 01=resta, 10=mult, 11=división.

---

## 10. VISUALIZACIÓN (U16 = 74LS47 + display ánodo común)

| Pin U16 | Señal | Conexión |
|---------|-------|----------|
| A (7) | R0 | U15 p4 |
| B (1) | R1 | U15 p7 |
| C (2) | R2 | U15 p9 |
| D (6) | R3 | U15 p12 |
| LT (3) | H | +5V |
| RBI (5)| H | +5V |
| BI/RBO (4) | ERROR_N | desde U9 (cuando ERROR=1 → 0 → display OFF) |
| a (15) | seg a | R 330–470Ω → display |
| b (14) | seg b | R → display |
| c (13) | seg c | R → display |
| d (12) | seg d | R → display |
| e (11) | seg e | R → display |
| f (10) | seg f | R → display |
| g (9)  | seg g | R → display |

**Común del display (ánodo) → +5V.** Una resistencia individual por segmento.

---

## 11. INDICADORES (LED)

### LED signo negativo
`NEGATIVE = (NOT S1) AND S0 AND NEG`
- NOT S1 → U9 (inversor libre) ó reusar; AND de 3 → U11/U12 libre.
- NEGATIVE → U9 → **NEGATIVE_N** (activo bajo).
- LED: ánodo a +5V → R 330Ω → cátodo controlado, **o** esquema activo-bajo:
  `+5V → R → LED → salida NEGATIVE_N`. Enciende solo si resta y A<B.

### LED error división
`ERROR = S1 AND S0 AND BZERO` (U12) → U9 → **ERROR_N**.
- `+5V → R 330Ω → LED → ERROR_N`. Enciende solo si división y B=00.
- ERROR_N también va a U16 pin4 → apaga display en error.

---

## 12. ALIMENTACIÓN

- Riel +5V regulado a pin VCC de los 16 chips.
- Riel GND común a pin GND de los 16 chips.
- **100 nF cerámico** VCC↔GND junto a CADA chip (16 condensadores).
- 1 condensador electrolítico 10–47 µF en la entrada de alimentación de la protoboard.
- Entradas lógicas fijas: usar GND (L) o +5V (H) como indica cada tabla.
- **Entradas de compuertas no usadas → fijar a L o H (nunca flotantes).**
- Salidas de compuertas no usadas → dejar sin conectar.
- Nunca unir dos salidas lógicas directamente.
