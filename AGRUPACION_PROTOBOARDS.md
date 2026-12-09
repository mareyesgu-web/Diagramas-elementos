# Agrupación por protoboards — Calculadora 2 bits (74LS)

Reparto de los 16 integrados en **5 protoboards**, elegido para que la mayoría de
las conexiones queden **dentro** de cada board (cables cortos) y crucen pocas señales
entre boards. Hoja visual: `hoja_maestra.svg`.

## Qué integrado va en cada protoboard

| Protoboard | Integrados | Bloque |
|------------|-----------|--------|
| **PB1** | U2, U3, U4, U9 | RESTA (2×283 + 86 + 04) |
| **PB2** | U1, U5, U6, U7 | SUMA (283) + MULTIPLICACIÓN (2×08 + 86) |
| **PB3** | U8, U10, U11, U12 | DIVISIÓN (08 + 32 + 2×11) |
| **PB4** | U13, U14, U15 | MULTIPLEXORES (3×157) |
| **PB5** | U16 | DISPLAY (74LS47) + LEDs |

> PB5 tiene espacio de sobra: ahí van también las **resistencias de segmento**,
> los **2 LEDs** (signo y error) y, si quieres, puedes mover el U9 (inversores) aquí
> si te queda más cómodo generar ERROR_N / NEGATIVE_N cerca del display.

## Señales que CRUZAN entre protoboards (cables largos — son ~25)

Estos son los únicos cables que viajan de una protoboard a otra. Déjalos un poco
más largos y de un color distinto para identificarlos:

| Desde | Señal(es) | Hacia |
|-------|-----------|-------|
| Switches | A0, A1, B0, B1 | PB1, PB2, PB3 |
| Switches | S0, S1 | PB4, PB3 |
| PB1 (U9) | N0, N1 | PB3 (división) |
| PB1 (U3) | MAG0–MAG3 | PB4 (U13 entrada B) |
| PB2 (U1) | SUM0–SUM2 | PB4 (U13 entrada A) |
| PB2 (mult) | P0–P3 | PB4 (U14 entrada A) |
| PB3 (U10,U11) | Q0, Q1 | PB4 (U14 entrada B) |
| PB3 (U12) | ERROR | PB5 (→ ERROR_N → display + LED) |
| PB4 (U15) | R0–R3 | PB5 (74LS47) |

## Reglas de alimentación entre protoboards

- Lleva **+5V** y **GND** a los rieles de las 5 protoboards.
- **Puentea los rieles** de todas: el +5V debe ser el mismo y, sobre todo, el
  **GND tiene que ser común** a las 5 (si no, los niveles lógicos no coinciden entre boards).
- Usa cables gruesos/cortos para estos puentes de alimentación.

## Orden sugerido de montaje y prueba (board por board)

1. **PB2 primero** (suma + mult): es el más independiente. Pruébalo con los switches.
2. **PB1** (resta) + sus inversores.
3. **PB3** (división).
4. **PB4** (multiplexores): conecta las salidas de PB1/PB2/PB3.
5. **PB5** (display): conecta R0–R3 y verifica cada operación.

Probar board por board te permite aislar fallos antes de tener todo conectado.
