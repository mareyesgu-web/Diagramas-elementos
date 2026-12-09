# Hojas por protoboard — Calculadora 2 bits (74LS)

Una hoja por cada protoboard, en el orden de la agrupación. Estilo híbrido:
cables dibujados para las conexiones **internas** (no se solapan, cada uno en su carril)
y **etiquetas** (◄ / ►) para las señales que **saltan** a otra protoboard.

| Protoboard | Integrados | Ver en el móvil |
|------------|-----------|-----------------|
| PB1 — Resta | U2, U4, U3, U9 | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/pb1_resta.svg) |
| PB2 — Suma + Mult | U1, U6, U5, U7 | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/pb2_suma_mult.svg) |
| PB3 — División | U11, U12, U10, U8 | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/pb3_division.svg) |
| PB4 — Multiplexores | U13, U14, U15 | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/pb4_mux.svg) |
| PB5 — Display + LEDs | U16 | [abrir](https://raw.githack.com/mareyesgu-web/Diagramas-elementos/main/pb5_display.svg) |

## Cómo leer

- **Cable de color** = conexión interna de esa protoboard. Nombre junto al tronco = señal.
- **► texto (rojo)** = señal que SALE hacia otra protoboard (dice a qué PB y pin).
- **◄ texto (verde)** = señal que ENTRA desde otra protoboard o desde los switches.
- Pinout físico real de cada chip (patillas en el orden del integrado).

## Recordatorios

- GND común a las 5 protoboards; +5V puenteado entre todas.
- Un 100nF entre VCC y GND junto a cada chip (o al menos repartidos; ver nota de desacoplo).
- 74LS157 (no 158). Verificar la muesca para orientar cada chip (pin 1 a la izquierda de la muesca).
- ERR_N y NEG_N se generan con inversores del 74LS04; puedes usar los libres del U9 (PB1) o un 04 extra en PB5.
