"""
Plan por etapas - límite de operación con un técnico de media jornada
Sube lambda para cada dotación con media jornada y mide los criterios del límite de operación
(sección 7 del informe): al menos el 70% de los equipos se entrega el mismo día y los equipos
pendientes no crecen durante el mes. Modelo de mes continuo (26 días), 30 réplicas.

Ejecutar: python etapas.py   -> resultados/etapas.csv
"""
import csv
import os

from simulacion import correr_mes

CASOS = [(2.5, [2.0, 2.25, 2.5]),    # 2 técnicos + 1 de media jornada
         (3.5, [3.0, 3.25, 3.5])]    # 3 técnicos + 1 de media jornada
COLUMNAS = ["rho_Reparación", "pct_mismo_dia", "pendientes_dia1", "pendientes_fin_mes", "W_reparados"]


def main():
    os.makedirs("resultados", exist_ok=True)
    filas = []
    print("PLAN POR ETAPAS - mes continuo (26 días), 30 réplicas, media +/- IC 95%\n")
    print(f"{'técnicos':>8} {'lam/h':>5} {'rho_rep':>7} {'% mismo día':>15} {'pend_d1':>12} "
          f"{'pend_d26':>12} {'W_rep':>6}")
    for tecnicos, lambdas in CASOS:
        for lam_h in lambdas:
            r, _ = correr_mes(lam_h / 60, tecnicos=tecnicos)
            fila = {"tecnicos": tecnicos, "lambda_h": lam_h}
            for k in COLUMNAS:
                fila[k], fila[k + "_ic"] = r[k]
            filas.append(fila)
            print(f"{tecnicos:8.1f} {lam_h:5.2f} {fila['rho_Reparación']:7.2f} "
                  f"{fila['pct_mismo_dia']:7.1f} +/- {fila['pct_mismo_dia_ic']:3.1f} "
                  f"{fila['pendientes_dia1']:5.1f} +/- {fila['pendientes_dia1_ic']:3.1f} "
                  f"{fila['pendientes_fin_mes']:5.1f} +/- {fila['pendientes_fin_mes_ic']:3.1f} "
                  f"{fila['W_reparados']:6.1f}")

    with open("resultados/etapas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        for fila in filas:
            w.writerow({k: round(v, 3) if isinstance(v, float) else v for k, v in fila.items()})
    print("\nGuardado en resultados/etapas.csv")


if __name__ == "__main__":
    main()
