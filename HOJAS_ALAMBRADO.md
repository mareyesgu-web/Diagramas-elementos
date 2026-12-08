# Hojas de alambrado — Calculadora 2 bits (74LS)

Esquemáticos estilo protoboard: cada chip con su pinout físico real y numerado.
Ábrelos desde el móvil con estos enlaces (se ven como imagen con zoom táctil):

| Hoja | Contenido | Ver en el móvil |
|------|-----------|-----------------|
| 1 | Entradas (switches) + SUMA | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja1_entradas_suma.svg) |
| 2 | RESTA (U2,U3,U4,U9) | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja2_resta.svg) |
| 3 | MULTIPLICACIÓN (U5,U6,U7) | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja3_multiplicacion.svg) |
| 4 | DIVISIÓN (U8,U9,U10,U11,U12) | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja4_division.svg) |
| 5 | MULTIPLEXORES (U13,U14,U15) | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja5_multiplexores.svg) |
| 6 | DISPLAY 74LS47 + LEDs | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/hoja6_display_indicadores.svg) |

## Cómo leer las hojas

- **Nº rojo** junto a cada patilla = número de PIN físico del chip (cuéntalos en el integrado real).
- **● punto verde** = conexión real entre cables. Si dos líneas se cruzan sin punto, NO se tocan.
- **Etiquetas de red** (en las hojas con muchos chips): conecta con cable todas las patillas que tengan el mismo nombre (ej. todas las que digan `NEG`).
- Pines sin usar se dejan sin número y sin conectar.

## Señales que saltan de una hoja a otra

| Señal | Sale de | Entra en |
|-------|---------|----------|
| A0,A1,B0,B1 | Switches (Hoja 1) | Suma, Resta, Mult, Div |
| S0,S1 | Switches (Hoja 1) | MUX U13/U14 (S0), U15 (S1); error y signo |
| SUM0..SUM3 | U1 (Hoja 1) | U13 (Hoja 5) entrada A |
| MAG0..MAG3 | U3 (Hoja 2) | U13 (Hoja 5) entrada B |
| MULT0..MULT3 | Hoja 3 | U14 (Hoja 5) entrada A |
| Q0,Q1 (DIV) | Hoja 4 | U14 (Hoja 5) entrada B |
| SR[3:0], MD[3:0] | U13,U14 | U15 (Hoja 5) |
| R0..R3 | U15 (Hoja 5) | 74LS47 (Hoja 6) |
| NEG | U9 (Hoja 2) | LED signo (Hoja 6) |
| ERROR | U12 (Hoja 4) | ERROR_N → 74LS47 y LED error (Hoja 6) |

> Pinout estándar DIP de la familia 74LS. Verifica contra el datasheet del chip físico antes de soldar.
