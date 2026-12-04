"""
Servicio técnico de celulares - Simulación con CIW
Red: [1] Recepción (s=1) -> [2] Reparación (s=3) -> [3] Control/entrega (s=1)
Unidad de tiempo: minutos

Dos formas de simular:
  - simular_dia(): un día de 10:00 a 19:00, el local parte vacío (caso base, pasos 5 y 6).
  - simular_mes(): 26 días hábiles seguidos; los equipos que quedan sin terminar al cierre
    siguen en el local al día siguiente (la noche es solo una pausa). Se usa para la prueba
    de carga y las mejoras, porque muestra si la cola se acumula de un día a otro.

Ejecutar: python simulacion.py   -> genera resultados/caso_base.csv
"""
import csv
import os
import statistics

import ciw

# ---------------- PARÁMETROS DEL CASO BASE ----------------
LAMBDA = 1.5 / 60          # 1,5 clientes por hora = 0,025 por minuto
T = 540                    # jornada de 10:00 a 19:00 (9 h)
DIAS_MES = 26              # lunes a sábado
REPLICAS = 30              # 30 réplicas (días o meses simulados)
NOMBRES = ["Recepción", "Reparación", "Control"]

SERVIDORES_BASE = (1, 3, 1)            # recepción, técnicos, control
P_NO_REPARABLE = 0.15                  # sale después de recepción
P_RETRABAJO = 0.10                     # falla la prueba y vuelve a reparación
REPARACION_BASE = (20, 40, 120)        # triangular (mínimo, moda, máximo) en minutos

# ---------------- ECONOMÍA (paso 4) ----------------
MARGEN = 33_000            # precio $60.000 - repuesto 45% (SUPUESTO)
SUELDO_TECNICO = 750_000
SUELDO_APOYO = 600_000     # recepción y control
ARRIENDO = 800_000         # SUPUESTO
OTROS = 300_000            # luz, internet, herramientas


def servidores_ciw(n):
    """
    n entero -> n servidores toda la jornada.
    n con media unidad (ej. 3.5) -> int(n) toda la jornada + 1 de media jornada
    (14:30 a 19:00, minutos 270 a 540 de cada día), con un turno de CIW.
    """
    if n == int(n):
        return int(n)
    base = int(n)
    # En cada cambio de turno CIW retira a todos los servidores y crea los del turno nuevo.
    # Con preemption=False los técnicos ocupados terminan su equipo aunque ya entró el turno
    # nuevo, y llegan a trabajar más técnicos que los del turno (hasta 7 con 3 + media jornada).
    # Con "resume" el equipo en curso lo retoma un técnico del turno nuevo desde donde quedó.
    return ciw.Schedule(numbers_of_servers=[base, base + 1], shift_end_dates=[270, T],
                        preemption="resume")


def crear_red(lam=LAMBDA, tecnicos=3, servidores=None, p_retrabajo=P_RETRABAJO,
              reparacion=REPARACION_BASE):
    """servidores=(recepción, técnicos, control). Si no se da, usa (1, tecnicos, 1)."""
    if servidores is None:
        servidores = (1, tecnicos, 1)
    rmin, rmoda, rmax = reparacion
    return ciw.create_network(
        arrival_distributions=[ciw.dists.Exponential(rate=lam), None, None],
        service_distributions=[
            ciw.dists.Triangular(lower=5, mode=10, upper=20),
            ciw.dists.Triangular(lower=rmin, mode=rmoda, upper=rmax),
            ciw.dists.Uniform(lower=8, upper=15),
        ],
        number_of_servers=[servidores_ciw(n) for n in servidores],
        routing=[[0.0, 1 - P_NO_REPARABLE, 0.0],   # desde 1: 85% a reparación, 15% sale
                 [0.0, 0.0, 1.0],                  # desde 2: 100% a control
                 [0.0, float(p_retrabajo), 0.0]],  # desde 3: 10% vuelve a reparación
    )


def capacidad_media(nodo):
    """Servidores promedio en la jornada (3.5 si hay un técnico de media jornada)."""
    if nodo.schedule is None:
        return nodo.c
    numeros, fines = nodo.schedule.numbers_of_servers, nodo.schedule.shift_end_dates
    inicios = [0] + list(fines[:-1])
    return sum(n * (f - i) for n, i, f in zip(numeros, inicios, fines)) / fines[-1]


def en_sistema(Q):
    """Equipos que siguen dentro del local (en cola o en atención)."""
    return sum(len(n.all_individuals) for n in Q.transitive_nodes)


def registros(Q):
    """Registros de servicio, incluidos los tramos interrumpidos por un cambio de turno."""
    return [r for r in Q.get_all_records() if r.record_type in ("service", "interrupted service")]


def tramo(r):
    """Minutos de servicio de un registro (un tramo interrumpido termina al cambiar el turno)."""
    return r.service_time if r.record_type == "service" else r.exit_date - r.service_start_date


def pasos(recs, nodo_id):
    """
    Cada paso terminado de un equipo por una estación: (llegada, salida, servicio total).
    Si el servicio se interrumpió en un cambio de turno, CIW deja un registro por tramo y el
    registro final cuenta como espera lo ya atendido; aquí se suman los tramos.
    """
    servicio, salida = {}, {}
    for r in recs:
        if r.node != nodo_id:
            continue
        clave = (r.id_number, r.arrival_date)
        servicio[clave] = servicio.get(clave, 0) + tramo(r)
        if r.record_type == "service":
            salida[clave] = r.exit_date
    return [(clave[1], salida[clave], servicio[clave]) for clave in salida]


def tiempo_ocupado(Q, recs, i, duracion):
    """Minutos ocupados de los servidores: tramos terminados más lo ya hecho de los en curso."""
    nodo = Q.transitive_nodes[i]
    ocupado = sum(tramo(r) for r in recs if r.node == i + 1)
    ocupado += sum(duracion - srv.cust.service_start_date for srv in nodo.servers if srv.busy)
    return ocupado


def utilizacion(Q, recs, i, duracion):
    """
    rho = tiempo ocupado de los servidores / (s * duracion).
    No se usa Q.transitive_nodes[i].server_utilisation porque, al simular por tramos
    (simular_mes), CIW suma dos veces el servicio en curso al cierre de cada día y la
    utilización puede salir > 1. En simular_dia ambos cálculos coinciden.
    """
    nodo = Q.transitive_nodes[i]
    return tiempo_ocupado(Q, recs, i, duracion) / (capacidad_media(nodo) * duracion)


def indicadores(Q, recs, duracion):
    """
    W y Wq: promedio por paso terminado por cada estación.
    L y Lq: promedio en el tiempo del número de equipos en la estación y en su fila, sumando
    también lo que llevan los equipos que siguen dentro al final (la ley de Little aplicada
    solo a los terminados los subestima cuando el horizonte es corto).
    rho por estación, W del sistema y equipos reparados.
    """
    resultado = {}
    for i, nombre in enumerate(NOMBRES):
        nodo_pasos = pasos(recs, i + 1)
        if not nodo_pasos:
            continue
        ocupado = tiempo_ocupado(Q, recs, i, duracion)
        en_estacion = sum(salida - llegada for llegada, salida, _ in nodo_pasos)
        en_estacion += sum(duracion - ind.arrival_date
                           for ind in Q.transitive_nodes[i].all_individuals)
        resultado[f"Wq_{nombre}"] = statistics.mean(s - a - srv for a, s, srv in nodo_pasos)
        resultado[f"W_{nombre}"] = statistics.mean(s - a for a, s, _ in nodo_pasos)
        resultado[f"Lq_{nombre}"] = (en_estacion - ocupado) / duracion
        resultado[f"L_{nombre}"] = en_estacion / duracion
        resultado[f"rho_{nombre}"] = ocupado / (capacidad_media(Q.transitive_nodes[i]) * duracion)

    # Tiempo total en el local por equipo, solo de los equipos que ya salieron del sistema:
    # los que siguen dentro al final no tienen su tiempo completo y bajarían el promedio.
    # W_sistema promedia todos los que salieron (incluye el 15% no reparable, que solo pasa
    # por recepción); W_reparados, solo los equipos entregados después de control.
    entrada, salida, reparado = {}, {}, {}
    for r in recs:
        entrada[r.id_number] = min(entrada.get(r.id_number, r.arrival_date), r.arrival_date)
        if r.destination == -1:
            salida[r.id_number] = r.exit_date
            reparado[r.id_number] = r.node == 3
    tiempos = {i: salida[i] - entrada[i] for i in salida}
    resultado["W_sistema"] = statistics.mean(tiempos.values())
    resultado["W_reparados"] = statistics.mean(t for i, t in tiempos.items() if reparado[i])

    # Equipos terminados = los que salieron desde control
    resultado["reparados"] = sum(1 for r in recs if r.node == 3 and r.destination == -1)
    return resultado


def simular_dia(semilla, lam=LAMBDA, tecnicos=3, **kw):
    """Un día: el local abre vacío a las 10:00 y se corta a las 19:00."""
    ciw.seed(semilla)
    Q = ciw.Simulation(crear_red(lam, tecnicos, **kw))
    Q.simulate_until_max_time(T)
    recs = registros(Q)
    resultado = indicadores(Q, recs, T)
    resultado["pendientes_cierre"] = en_sistema(Q)
    return resultado


def simular_mes(semilla, lam=LAMBDA, tecnicos=3, dias=DIAS_MES, **kw):
    """26 días hábiles seguidos. Lo que queda al cierre se sigue atendiendo al otro día."""
    ciw.seed(semilla)
    Q = ciw.Simulation(crear_red(lam, tecnicos, **kw))
    pendientes = []
    for d in range(1, dias + 1):
        Q.simulate_until_max_time(T * d)
        pendientes.append(en_sistema(Q))
    recs = registros(Q)
    resultado = indicadores(Q, recs, T * dias)
    resultado["reparados_dia"] = resultado.pop("reparados") / dias
    # % de equipos reparados que se entregan el mismo día en que llegaron
    llegada = {}
    for r in recs:
        llegada[r.id_number] = min(llegada.get(r.id_number, r.arrival_date), r.arrival_date)
    salidas = [r for r in recs if r.node == 3 and r.destination == -1]
    mismo_dia = sum(1 for r in salidas if int(llegada[r.id_number] // T) == int(r.exit_date // T))
    resultado["pct_mismo_dia"] = 100 * mismo_dia / len(salidas)
    resultado["pendientes_dia1"] = pendientes[0]
    resultado["pendientes_fin_mes"] = pendientes[-1]
    resultado["pendientes_max"] = max(pendientes)
    return resultado, pendientes


def resumir(corridas):
    """Media e intervalo de confianza 95% (t de Student, n-1 grados de libertad)."""
    t_95 = {30: 2.045, 20: 2.093, 10: 2.262}.get(len(corridas), 2.045)
    resumen = {}
    for clave in corridas[0]:
        valores = [c[clave] for c in corridas if clave in c]
        media = statistics.mean(valores)
        ic = t_95 * statistics.stdev(valores) / len(valores) ** 0.5
        resumen[clave] = (media, ic)
    return resumen


def correr_escenario(lam=LAMBDA, tecnicos=3, **kw):
    return resumir([simular_dia(s, lam, tecnicos, **kw) for s in range(REPLICAS)])


def correr_mes(lam=LAMBDA, tecnicos=3, replicas=REPLICAS, **kw):
    corridas, curvas = [], []
    for s in range(replicas):
        r, p = simular_mes(s, lam, tecnicos, **kw)
        corridas.append(r)
        curvas.append(p)
    return resumir(corridas), curvas


def costos_mensuales(servidores=SERVIDORES_BASE):
    rec, tec, ctrl = servidores
    return tec * SUELDO_TECNICO + (rec + ctrl) * SUELDO_APOYO + ARRIENDO + OTROS


def utilidad_mensual(reparados_dia, servidores=SERVIDORES_BASE, costo_extra=0):
    margen = reparados_dia * DIAS_MES * MARGEN
    costos = costos_mensuales(servidores) + costo_extra
    return margen, costos, margen - costos


def guardar_csv(resumen, ruta):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["indicador", "media", "ic95"])
        for clave, (media, ic) in resumen.items():
            escritor.writerow([clave, round(media, 3), round(ic, 3)])


if __name__ == "__main__":
    print(f"CASO BASE - lambda = {LAMBDA * 60} clientes/h, servidores {SERVIDORES_BASE}, "
          f"{REPLICAS} réplicas de un día (media +/- IC 95%)\n")
    resumen = correr_escenario()
    guardar_csv(resumen, "resultados/caso_base.csv")
    for clave, (media, ic) in resumen.items():
        print(f"{clave:20s} {media:8.2f} +/- {ic:.2f}")
    ing, cos, util = utilidad_mensual(resumen["reparados"][0])
    print(f"\nEconomía mensual (reparados/día x {DIAS_MES} días x ${MARGEN:,} de margen):")
    print(f"  margen ${ing:,.0f} - costos ${cos:,.0f} = utilidad ${util:,.0f}")
    print("\nGuardado en resultados/caso_base.csv")
