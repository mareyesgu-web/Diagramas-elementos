"""
Verificador logico de la calculadora digital de 2 bits (familia 74LS).

Modela cada bloque EXACTAMENTE como esta descrito en la especificacion,
usando las ecuaciones booleanas tal cual se dieron. El objetivo es comprobar,
antes de montar en protoboard, si el diseno produce los resultados correctos.

No "arregla" nada: implementa lo escrito y lo compara contra la aritmetica real.
"""

# ---------------------------------------------------------------------------
# Utilidades de logica booleana (0/1)
# ---------------------------------------------------------------------------
def NOT(a):
    return 1 - a

def AND(*xs):
    r = 1
    for x in xs:
        r &= x
    return r

def OR(*xs):
    r = 0
    for x in xs:
        r |= x
    return r

def XOR(a, b):
    return a ^ b


# ---------------------------------------------------------------------------
# Adder de 4 bits que modela el 74LS283:  S[3:0], C4 = A + B + C0
# ---------------------------------------------------------------------------
def add4(a_bits, b_bits, c0):
    """a_bits, b_bits: listas [b0,b1,b2,b3] (LSB primero). Devuelve (S[0..3], C4)."""
    carry = c0
    s = []
    for i in range(4):
        total = a_bits[i] + b_bits[i] + carry
        s.append(total & 1)
        carry = total >> 1
    return s, carry  # s = [S1,S2,S3,S4] (LSB primero), carry = C4


# ---------------------------------------------------------------------------
# BLOQUE SUMA  (74LS283)
# ---------------------------------------------------------------------------
def bloque_suma(A1, A0, B1, B0):
    # A del sumador = 00 A1 A0 ; B = 00 B1 B0 ; C0 = 0
    a = [A0, A1, 0, 0]
    b = [B0, B1, 0, 0]
    s, c4 = add4(a, b, 0)
    # SUM[3:0] = [0, S3, S2, S1]  -> bit3 forzado a 0 segun spec
    SUM0, SUM1, SUM2, SUM3 = s[0], s[1], s[2], 0
    return [SUM0, SUM1, SUM2, SUM3]


# ---------------------------------------------------------------------------
# BLOQUE RESTA  (2x 74LS283 + 74LS86 + 74LS04)
# ---------------------------------------------------------------------------
def bloque_resta(A1, A0, B1, B0):
    # Etapa 1: A + NOT(B) + 1  (complemento a dos)
    a = [A0, A1, 0, 0]
    # B3,B4 = nivel alto (1); C0 = alto (1)
    b = [NOT(B0), NOT(B1), 1, 1]
    d, c4 = add4(a, b, 1)
    D0, D1, D2, D3 = d
    NEG = NOT(c4)

    # Etapa 2: Xi = Di XOR NEG ; luego X + 0 + NEG
    X = [XOR(D0, NEG), XOR(D1, NEG), XOR(D2, NEG), XOR(D3, NEG)]
    mag, _c4b = add4(X, [0, 0, 0, 0], NEG)
    MAG0, MAG1, MAG2, MAG3 = mag
    return [MAG0, MAG1, MAG2, MAG3], NEG


# ---------------------------------------------------------------------------
# BLOQUE MULTIPLICACION  (74LS08 + 74LS86)
# ---------------------------------------------------------------------------
def bloque_mult(A1, A0, B1, B0):
    T0 = AND(A0, B0)
    X  = AND(A1, B0)
    Y  = AND(A0, B1)
    Z  = AND(A1, B1)

    P0 = T0
    P1 = XOR(X, Y)
    C1 = AND(X, Y)
    P2 = XOR(Z, C1)
    P3 = AND(Z, C1)
    return [P0, P1, P2, P3]


# ---------------------------------------------------------------------------
# BLOQUE DIVISION  (74LS04 + 74LS08 + 74LS11 + 74LS32)
# ---------------------------------------------------------------------------
def bloque_div(A1, A0, B1, B0, S1, S0):
    N0 = NOT(B0)
    N1 = NOT(B1)

    Q1 = AND(A1, N1, B0)

    T1 = OR(N1, A1)
    T2 = AND(A0, B0, T1)
    T3 = AND(A1, B1, N0)
    Q0 = OR(T2, T3)

    BZERO = AND(N1, N0)
    ERROR = AND(S1, S0, BZERO)

    # DIV[3:0] = [0,0,Q1,Q0]
    return [Q0, Q1, 0, 0], ERROR, BZERO


# ---------------------------------------------------------------------------
# MULTIPLEXORES (74LS157): S=0 -> A, S=1 -> B
# ---------------------------------------------------------------------------
def mux4(busA, busB, sel):
    return [busB[i] if sel else busA[i] for i in range(4)]


# ---------------------------------------------------------------------------
# Calculadora completa segun la especificacion
# ---------------------------------------------------------------------------
def calculadora(A1, A0, B1, B0, S1, S0):
    SUM = bloque_suma(A1, A0, B1, B0)
    MAG, NEG = bloque_resta(A1, A0, B1, B0)
    MULT = bloque_mult(A1, A0, B1, B0)
    DIV, ERROR, BZERO = bloque_div(A1, A0, B1, B0, S1, S0)

    SR = mux4(SUM, MAG, S0)      # S0=0 suma, S0=1 resta
    MD = mux4(MULT, DIV, S0)     # S0=0 mult, S0=1 div
    R  = mux4(SR, MD, S1)        # S1=0 SR, S1=1 MD

    valor = R[0] + 2 * R[1] + 4 * R[2] + 8 * R[3]

    NEGATIVE = AND(NOT(S1), S0, NEG)  # LED resta negativa
    return {
        "R": R, "valor": valor,
        "ERROR": ERROR, "NEGATIVE": NEGATIVE, "NEG": NEG,
        "SUM": SUM, "MAG": MAG, "MULT": MULT, "DIV": DIV,
    }


# ---------------------------------------------------------------------------
# Verificacion contra la aritmetica real
# ---------------------------------------------------------------------------
def bits(val):
    """devuelve (b1,b0) de un valor 0..3."""
    return (val >> 1) & 1, val & 1

def esperado(A, B, S1, S0):
    if (S1, S0) == (0, 0):   # suma
        return A + B, False, False
    if (S1, S0) == (0, 1):   # resta -> magnitud + bandera signo
        return abs(A - B), (A < B), False
    if (S1, S0) == (1, 0):   # mult
        return A * B, False, False
    if (S1, S0) == (1, 1):   # division
        if B == 0:
            return None, False, True   # error, display inhibido
        return A // B, False, False

OPS = {(0, 0): "A + B", (0, 1): "A - B", (1, 0): "A x B", (1, 1): "A / B"}

def main():
    fallos = []
    total = 0
    print("=" * 72)
    print("VERIFICACION EXHAUSTIVA  (A,B in 0..3 ; 4 operaciones = 64 casos)")
    print("=" * 72)
    for S1 in (0, 1):
        for S0 in (0, 1):
            op = OPS[(S1, S0)]
            print(f"\n--- Operacion {S1}{S0} = {op} ---")
            print(f"{'A':>2} {'B':>2} | {'esperado':>8} | {'display':>7} | "
                  f"{'ERR':>3} {'NEG':>3} | estado")
            for A in range(4):
                for B in range(4):
                    A1, A0 = bits(A)
                    B1, B0 = bits(B)
                    r = calculadora(A1, A0, B1, B0, S1, S0)
                    exp_val, exp_neg, exp_err = esperado(A, B, S1, S0)
                    total += 1

                    ok = True
                    motivo = []

                    if exp_err:
                        if r["ERROR"] != 1:
                            ok = False; motivo.append("no detecto div/0")
                        exp_show = "ERROR"
                    else:
                        if r["ERROR"] != 0:
                            ok = False; motivo.append("ERROR falso")
                        if r["valor"] != exp_val:
                            ok = False
                            motivo.append(f"valor {r['valor']}!={exp_val}")
                        exp_show = str(exp_val)

                    # bandera de signo solo aplica a la resta
                    if (S1, S0) == (0, 1):
                        if r["NEGATIVE"] != (1 if exp_neg else 0):
                            ok = False; motivo.append("LED signo mal")

                    disp = "OFF" if r["ERROR"] else str(r["valor"])
                    estado = "OK" if ok else "FALLA: " + ", ".join(motivo)
                    print(f"{A:>2} {B:>2} | {exp_show:>8} | {disp:>7} | "
                          f"{r['ERROR']:>3} {r['NEGATIVE']:>3} | {estado}")
                    if not ok:
                        fallos.append((op, A, B, r, exp_val, exp_neg, exp_err,
                                       motivo))

    print("\n" + "=" * 72)
    print(f"RESUMEN: {total - len(fallos)}/{total} casos correctos, "
          f"{len(fallos)} fallos")
    print("=" * 72)
    if fallos:
        print("\nDETALLE DE FALLOS:")
        for op, A, B, r, ev, en, ee, motivo in fallos:
            print(f"  [{op}] A={A} B={B}: {', '.join(motivo)}  "
                  f"(R={r['R']}, SUM={r['SUM']}, MAG={r['MAG']}, "
                  f"MULT={r['MULT']}, DIV={r['DIV']})")


def _ejecutar_verificacion_consola():
    main()


# ---------------------------------------------------------------------------
# Generador de la tabla de comprobacion en formato Markdown (para informe)
# ---------------------------------------------------------------------------
def generar_tabla_markdown(ruta="04_tabla_comprobacion.md"):
    lineas = []
    ap = lineas.append
    ap("# Tabla de comprobación de resultados — Calculadora 2 bits (74LS)\n")
    ap("> Generada automáticamente desde el simulador lógico "
       "(`verificar_calculadora.py`).")
    ap("> Cada fila es el resultado REAL que producen las ecuaciones del "
       "diseño, comparado con la aritmética esperada.\n")
    ap("**Codificación de entradas:** A = A1A0 (binario), B = B1B0. "
       "Valores 0–3.\n")
    ap("**Selección:** S1S0 → 00 suma · 01 resta · 10 mult · 11 división.\n")

    total = 0
    correctos = 0
    for S1 in (0, 1):
        for S0 in (0, 1):
            op = OPS[(S1, S0)]
            ap(f"\n## Operación {S1}{S0} = {op}\n")
            ap("| A | B | A(bin) | B(bin) | R(bin) R3R2R1R0 | Display | "
               "LED signo | LED error | Esperado | ¿OK? |")
            ap("|---|---|--------|--------|------------------|---------|"
               "-----------|-----------|----------|------|")
            for A in range(4):
                for B in range(4):
                    A1, A0 = bits(A)
                    B1, B0 = bits(B)
                    r = calculadora(A1, A0, B1, B0, S1, S0)
                    exp_val, exp_neg, exp_err = esperado(A, B, S1, S0)
                    total += 1
                    Rb = f"{r['R'][3]}{r['R'][2]}{r['R'][1]}{r['R'][0]}"
                    led_s = "●" if r["NEGATIVE"] else "·"
                    led_e = "●" if r["ERROR"] else "·"
                    if exp_err:
                        disp = "OFF"
                        esperado_txt = "ERROR (div/0)"
                        ok = (r["ERROR"] == 1)
                    else:
                        disp = str(r["valor"])
                        esperado_txt = str(exp_val)
                        ok = (r["ERROR"] == 0 and r["valor"] == exp_val)
                        if (S1, S0) == (0, 1):
                            ok = ok and (r["NEGATIVE"] == (1 if exp_neg else 0))
                    if ok:
                        correctos += 1
                    ab = f"{A1}{A0}"
                    bb = f"{B1}{B0}"
                    ap(f"| {A} | {B} | {ab} | {bb} | {Rb} | {disp} | "
                       f"{led_s} | {led_e} | {esperado_txt} | "
                       f"{'✅' if ok else '❌'} |")

    ap(f"\n## Resumen\n")
    ap(f"**{correctos}/{total} casos correctos.** "
       f"{'Todas las operaciones verificadas.' if correctos == total else 'HAY FALLOS.'}\n")
    ap("Leyenda: ● = LED encendido · · = apagado · Display OFF = inhibido por ERROR.\n")

    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas))
    print(f"Tabla escrita en {ruta} ({correctos}/{total} correctos)")


if __name__ == "__main__":
    # descomenta main() para la verificacion por consola
    generar_tabla_markdown()
