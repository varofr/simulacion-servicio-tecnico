"""
Paso 8 - Mejoras
Compara alternativas en dos escenarios de demanda, con el modelo de mes continuo
(26 días, 30 réplicas). Se mide servicio (tiempos, pendientes, % entregado el mismo día)
y plata (utilidad mensual).

Escenario A - demanda actual (1,5 clientes/h): la prueba de carga mostró holgura
  (rho de reparación ~0,46). Pregunta: ¿se puede operar con menos técnicos?
Escenario B - crecimiento (3 clientes/h, el doble): con 3 técnicos rho de reparación ~0,93
  y los pendientes se acumulan. Pregunta: ¿qué mejora conviene?

Alternativas:
  - Técnicos: 2, 2.5, 3, 3.5 o 4. "x.5" = un técnico extra de media jornada (14:30 a 19:00),
    sueldo a la mitad (SUPUESTO).
  - Bajar el retrabajo de 10% a 3% (SUPUESTO: con un checklist de prueba en el puesto del
    técnico). Se prueba con y sin costo de tiempo (+5 min por reparación).

Ejecutar: python mejoras.py   -> resultados/mejoras.csv
"""
import csv
import os

from simulacion import (DIAS_MES, MARGEN, REPARACION_BASE, P_RETRABAJO, correr_mes,
                        costos_mensuales, utilidad_mensual)

ESCENARIOS = [
    # (escenario, nombre, lambda_h, parámetros)
    ("A", "A0 Caso base: 3 técnicos", 1.5, dict(tecnicos=3)),
    ("A", "A1 2 técnicos", 1.5, dict(tecnicos=2)),
    ("A", "A2 2 técnicos + 1 media jornada", 1.5, dict(tecnicos=2.5)),
    ("B", "B0 Sin cambios: 3 técnicos", 3.0, dict(tecnicos=3)),
    ("B", "B1 3 técnicos + 1 media jornada", 3.0, dict(tecnicos=3.5)),
    ("B", "B2 4 técnicos", 3.0, dict(tecnicos=4)),
    ("B", "B3 Retrabajo 3%", 3.0, dict(tecnicos=3, p_retrabajo=0.03)),
    ("B", "B4 Retrabajo 3% con +5 min por reparación", 3.0,
     dict(tecnicos=3, p_retrabajo=0.03, reparacion=(25, 45, 125))),
    ("B", "B5 3 técnicos + media jornada + retrabajo 3%", 3.0,
     dict(tecnicos=3.5, p_retrabajo=0.03)),
]


def lambda_max_reparacion(tecnicos, p_retrabajo=P_RETRABAJO, reparacion=REPARACION_BASE):
    """Demanda (clientes/h) en que reparación llega a rho = 1 (cálculo de capacidad)."""
    media = sum(reparacion) / 3                     # media de la triangular, en minutos
    visitas = 0.85 / (1 - p_retrabajo)              # veces que pasa por reparación por cliente
    return tecnicos * (60 / media) / visitas


def main():
    os.makedirs("resultados", exist_ok=True)
    filas = []
    print("MEJORAS - modelo de mes continuo (26 días), 30 réplicas, media +/- IC 95%\n")
    for esc, nombre, lam_h, kw in ESCENARIOS:
        r, _ = correr_mes(lam_h / 60, **kw)
        tec = kw["tecnicos"]
        ing, cos, util = utilidad_mensual(r["reparados_dia"][0], (1, tec, 1))
        lmax = lambda_max_reparacion(tec, kw.get("p_retrabajo", P_RETRABAJO),
                                     kw.get("reparacion", REPARACION_BASE))
        fila = {"escenario": esc, "alternativa": nombre, "lambda_h": lam_h, "tecnicos": tec,
                "p_retrabajo": kw.get("p_retrabajo", P_RETRABAJO),
                "lambda_max_teorico": lmax}
        for k in ["Wq_Reparación", "rho_Recepción", "rho_Reparación", "rho_Control",
                  "W_sistema", "W_reparados", "pct_mismo_dia", "reparados_dia", "pendientes_fin_mes",
                  "pendientes_max"]:
            fila[k], fila[k + "_ic"] = r[k]
        fila.update(margen=ing, costos=cos, utilidad=util)
        filas.append(fila)

        print(f"{nombre}  (lambda = {lam_h}/h)")
        print(f"   Wq reparación {fila['Wq_Reparación']:6.1f} +/- {fila['Wq_Reparación_ic']:5.1f} min"
              f" | rho reparación {fila['rho_Reparación']:.2f}"
              f" | W sistema {fila['W_sistema']:6.1f} +/- {fila['W_sistema_ic']:5.1f} min"
              f" | W reparados {fila['W_reparados']:6.1f} +/- {fila['W_reparados_ic']:5.1f} min")
        print(f"   entregados el mismo día {fila['pct_mismo_dia']:5.1f}%"
              f" | pendientes al cierre día 26 {fila['pendientes_fin_mes']:5.1f}"
              f" (máx. {fila['pendientes_max']:.1f})"
              f" | lambda máx. teórico {lmax:.2f}/h")
        print(f"   reparados/día {fila['reparados_dia']:5.2f} -> margen ${ing:,.0f}"
              f" - costos ${cos:,.0f} = utilidad ${util:,.0f}\n")

    with open("resultados/mejoras.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        for fila in filas:
            w.writerow({k: round(v, 3) if isinstance(v, float) else v for k, v in fila.items()})
    print(f"Margen por reparación ${MARGEN:,}, {DIAS_MES} días/mes. Guardado en resultados/mejoras.csv")


if __name__ == "__main__":
    main()
