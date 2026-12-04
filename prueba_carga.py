"""
Paso 7 - Prueba de carga
Sube lambda desde el caso base (1,5 clientes/h) hasta 5 clientes/h con 3 técnicos y mide
cómo se comportan las colas, para encontrar la demanda máxima y el cuello de botella.

Se usan los dos modelos:
  A) Un día (el local abre vacío): Wq, rho, reparados y equipos pendientes al cierre.
  B) Mes continuo (26 días, los pendientes pasan al día siguiente): muestra si la cola se
     acumula de un día a otro. Si los pendientes crecen día a día, el local no da abasto.

Capacidad teórica (para comparar):
  Reparación: entra 0,85 * lambda / 0,90 = 0,944 * lambda (por el 10% de retrabajo).
  3 técnicos x 1 equipo/h  ->  lambda_max = 3 / 0,944 = 3,18 clientes/h.
  Recepción: 60 / 11,67 min = 5,14 clientes/h.
  Control: recibe 0,944 * lambda; 60 / 11,5 min = 5,22/h -> lambda_max = 5,52 clientes/h.

Ejecutar: python prueba_carga.py   -> resultados/carga_dia.csv, carga_mes.csv, carga_mes_curvas.csv
"""
import csv
import os
import statistics

from simulacion import correr_escenario, correr_mes, NOMBRES

LAMBDAS_H = [1.5, 2.0, 2.5, 2.75, 3.0, 3.25, 3.5, 4.0, 4.5, 5.0]   # clientes por hora
TECNICOS = 3


def capacidad_teorica(tecnicos=TECNICOS):
    factor_rep = 0.85 / 0.90                 # visitas a reparación por cliente que llega
    return {
        "Recepción": 60 / 11.667,
        "Reparación": tecnicos * 1.0 / factor_rep,
        "Control": (60 / 11.5) / factor_rep,
    }


def main(tecnicos=TECNICOS, sufijo=""):
    os.makedirs("resultados", exist_ok=True)
    cap = capacidad_teorica(tecnicos)
    print(f"PRUEBA DE CARGA - {tecnicos} técnicos, 30 réplicas por punto")
    print("Capacidad teórica (clientes/h): " +
          ", ".join(f"{k} {v:.2f}" for k, v in cap.items()))

    # ---------- A) modelo de un día ----------
    cols_dia = ["Wq_Recepción", "Wq_Reparación", "Wq_Control", "rho_Recepción",
                "rho_Reparación", "rho_Control", "W_sistema", "W_reparados", "reparados",
                "pendientes_cierre"]
    filas_dia = []
    print("\nA) UN DÍA (abre vacío, corta a las 19:00) - medias")
    print(f"{'lam/h':>5} {'Wq_rec':>7} {'Wq_rep':>7} {'Wq_ctl':>7} {'rho_rec':>7} "
          f"{'rho_rep':>7} {'rho_ctl':>7} {'W_sis':>6} {'W_rep':>6} {'repar':>6} {'pend':>5}")
    for lam_h in LAMBDAS_H:
        r = correr_escenario(lam_h / 60, tecnicos)
        fila = {"lambda_h": lam_h}
        for c in cols_dia:
            fila[c], fila[c + "_ic"] = r[c]
        filas_dia.append(fila)
        print(f"{lam_h:5.2f} " + " ".join(
            f"{fila[c]:{6 if c in ('W_sistema', 'W_reparados', 'reparados') else 5 if c == 'pendientes_cierre' else 7}.2f}"
            for c in cols_dia))
    escribir(f"resultados/carga_dia{sufijo}.csv", filas_dia)

    # ---------- B) modelo de mes continuo ----------
    cols_mes = ["Wq_Recepción", "Wq_Reparación", "Wq_Control", "rho_Recepción",
                "rho_Reparación", "rho_Control", "W_sistema", "W_reparados", "reparados_dia", "pct_mismo_dia",
                "pendientes_dia1", "pendientes_fin_mes", "pendientes_max"]
    filas_mes, curvas = [], []
    print("\nB) MES CONTINUO (26 días, los pendientes pasan al día siguiente) - medias")
    print(f"{'lam/h':>5} {'Wq_rep':>7} {'rho_rec':>7} {'rho_rep':>7} {'rho_ctl':>7} "
          f"{'W_sis':>7} {'W_rep':>7} {'rep/día':>7} {'%mismo':>6} {'pend_d1':>7} {'pend_d26':>8}")
    for lam_h in LAMBDAS_H:
        r, c = correr_mes(lam_h / 60, tecnicos)
        fila = {"lambda_h": lam_h}
        for k in cols_mes:
            fila[k], fila[k + "_ic"] = r[k]
        filas_mes.append(fila)
        prom_dia = [statistics.mean(p[d] for p in c) for d in range(len(c[0]))]
        curvas.append({"lambda_h": lam_h, **{f"dia_{d + 1}": round(v, 2)
                                              for d, v in enumerate(prom_dia)}})
        print(f"{lam_h:5.2f} {fila['Wq_Reparación']:7.1f} {fila['rho_Recepción']:7.2f} "
              f"{fila['rho_Reparación']:7.2f} {fila['rho_Control']:7.2f} "
              f"{fila['W_sistema']:7.1f} {fila['W_reparados']:7.1f} {fila['reparados_dia']:7.2f} {fila['pct_mismo_dia']:6.1f} "
              f"{fila['pendientes_dia1']:7.1f} {fila['pendientes_fin_mes']:8.1f}")
    escribir(f"resultados/carga_mes{sufijo}.csv", filas_mes)
    escribir(f"resultados/carga_mes_curvas{sufijo}.csv", curvas)
    return filas_dia, filas_mes


def escribir(ruta, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        for fila in filas:
            w.writerow({k: round(v, 3) if isinstance(v, float) else v for k, v in fila.items()})


if __name__ == "__main__":
    main()
