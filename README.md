# Calculadora digital de 2 bits (familia 74LS)

Diseño lógico y diagramas de una calculadora digital construida solo con
circuitos integrados 74LS (sin microcontroladores ni programación).

- Dos operandos A y B de 2 bits (valores 0–3).
- 4 operaciones seleccionadas con S1S0: `00` suma · `01` resta · `10` multiplicación · `11` división.
- Resultado en display de 7 segmentos de ánodo común (74LS47).
- LED de signo negativo para la resta y LED de error para la división entre cero.

## Archivos

| Archivo | Contenido |
|---------|-----------|
| `02_diagrama_bloques.svg` | Diagrama general por bloques (flujo de señales). |
| `03_esquematico_detallado.svg` | Diagrama de conexiones físicas con integrados y pines. |
| `01_tabla_conexiones_pin_a_pin.md` | Tabla de conexiones pin a pin de los 16 CI. |
| `04_tabla_comprobacion.md` | Comprobación de las 4 operaciones (64 casos). |
| `verificar_calculadora.py` | Simulador lógico que verifica el diseño y genera la tabla. |

## Verificación

El diseño fue simulado con las ecuaciones booleanas exactas de cada bloque y
probado en los 64 casos posibles (A×B × 4 operaciones): **64/64 correctos**,
incluidas las banderas de signo y de error de división entre cero.

Ejecutar la verificación:

```bash
python3 verificar_calculadora.py   # regenera 04_tabla_comprobacion.md
```

> **Nota sobre los pines:** los números de pin corresponden al estándar DIP de
> la familia 74LS. Contrástalos con el datasheet del chip físico antes de montar.
