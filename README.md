# Simulación de colas con CIW – Servicio técnico de celulares

**Trabajo 2 – Desempeño de Sistemas (INFB8091) – UTEM, Semestre 2 2026**

**Integrantes:** Álvaro Arellano, Neil Jara, Gabriel Durán e Ian Torrealba · **Profesor:** Javier Aranda Bellenger

Modelamos un servicio técnico de celulares en Santiago como una red de colas de tres estaciones,
lo simulamos con la biblioteca **CIW** de Python, buscamos la demanda máxima que aguanta y
evaluamos mejoras en tiempos y en plata.

> Unidades: tiempos en **minutos**, demanda λ en **clientes por hora** (en el código se divide por 60).
> Todos los resultados son **media ± IC 95%** sobre 30 réplicas (t de Student, 29 g.l.).
> Notación de la Cátedra 3.1 (teoría de colas): T = W, Tq = Wq, N = L y Nq = Lq.

## Resumen de hallazgos

- **Corrección en el cálculo de ρ.** Al simular un mes día por día, CIW cuenta dos veces el trabajo que
  queda a medias al cierre y ρ salía 1,05. Se reemplazó por un cálculo propio desde los registros. En el
  modelo de un día da exactamente lo mismo que CIW, así que los resultados del caso base (pasos 1 a 6)
  no cambian (sección 5).
- **Turno de media jornada.** Al cambiar de turno, CIW deja trabajando a los técnicos ocupados además
  de los del turno nuevo (llegaban a 7 a la vez). Se usa `preemption="resume"`: el equipo en curso lo
  retoma un técnico del turno nuevo, sin capacidad extra (sección 5).
- **Demanda máxima con 3 técnicos.**
  - Límite teórico: **3,18 clientes/h**, cuando reparación llega a ρ = 1.
  - Límite de operación recomendado: **≈ 2,75 clientes/h**, con dos criterios que fijamos como grupo:
    que los pendientes no crezcan durante el mes y que al menos el 70% de los equipos se entregue el
    mismo día. Con 2,75/h se entrega el mismo día el 69,6% ± 1,9 (el IC incluye el 70%).
  - El cuello de botella es **reparación**. Con 3,25 clientes/h los pendientes pasan de 8 a 36 en un
    mes (sección 7).
- **Con la demanda actual sobra un técnico.** Con 2 técnicos más uno de media jornada se sigue
  entregando el mismo día el 82% de los equipos, un equipo reparado tarda ~11 min más (112 en vez de
  100) y se ahorran $375.000 al mes (sección 8, escenario A).
- **Si la demanda se duplica (λ = 3), las alternativas se diferencian por el servicio, no por la plata,**
  porque el local ya repara todo lo que llega. Un técnico de media jornada cuesta $375.000 al mes y sube
  la entrega el mismo día de 57% a 77% (escenario B).
- **Bajar el retrabajo no sirve si alarga la reparación.** Si el control extra le agrega 5 minutos a
  cada reparación, el resultado queda igual que no hacer nada: las diferencias con B0 están dentro del
  ruido (escenario B, B4).
- **La utilidad del caso base es ≈ $5,1 M al mes, no $3,5 M.** El modelo de un día no cuenta los equipos
  que se terminan al día siguiente (sección 6).

---

## 1. Problema

En horas de más demanda los equipos se acumulan esperando a un técnico, y algunas reparaciones
fallan en la prueba final y vuelven a reparación. Con la simulación queremos responder:

1. ¿Cuántos técnicos se necesitan?
2. ¿Cuál es la demanda máxima que aguanta el local y dónde está el cuello de botella?
3. ¿El negocio da ganancia, y qué mejora conviene si la demanda crece?

La entidad que hace la fila es el **equipo** (celular), no la persona: el cliente lo deja y lo
retira después.

## 2. Red de colas

```
Llegadas -> [1] Recepción (s=1) -> [2] Reparación (s=3) -> [3] Control y entrega (s=1) -> Salida
                 |                         ^                        |
                 +-- 15% no reparable ---> Salida                   |
                                           +---- 10% falla prueba --+
```

| Nodo | Estación | Servidores | Servicio (min) |
|---|---|---|---|
| 1 | Recepción y diagnóstico | 1 persona | Triangular(5, 10, 20), media 11,7 |
| 2 | Reparación | 3 técnicos en paralelo | Triangular(20, 40, 120), media 60 |
| 3 | Control de calidad y entrega | 1 persona | Uniforme(8, 15), media 11,5 |

**Cumplimiento de requisitos:** 3 colas en serie (1 → 2 → 3; se piden al menos 2) y una estación con
**s = 3** (reparación).

**Por qué no se resuelve con las fórmulas del ramo:**
- **Retrabajo:** el ciclo 3 → 2 hace que la llegada a reparación no sea Poisson y que un equipo pase
  varias veces por la misma cola.
- **Servicios no exponenciales:** triangular y uniforme (M/G/s no tiene fórmula cerrada para Wq).
- **Horizonte finito:** el local abre vacío y cierra a las 19:00, así que nunca llega a estado
  estable; las fórmulas M/M/s suponen estado estable.
- **En las mejoras:** un técnico de media jornada (número de servidores que cambia durante el día).

## 3. Parámetros y justificación

| Parámetro | Valor | Justificación |
|---|---|---|
| λ | 1,5 clientes/h (0,025/min), llegadas exponenciales | Clientes independientes sin hora agendada (proceso de Poisson). Es ~2 veces el λ de equilibrio económico (sección 4). |
| Servicio en recepción | Triangular(5, 10, 20) min: media 11,7 min, μ = 5,14/h | Revisión rápida que a veces se alarga. |
| Servicio en reparación | Triangular(20, 40, 120) min: media 60 min, μ = 1/h por técnico; s = 3 | Cambio de batería ~20 min, pantalla difícil ~2 h. |
| Servicio en control | Uniforme(8, 15) min: media 11,5 min, μ = 5,22/h | Pruebas y cobro. |
| Ruteo | 15% sale desde recepción (no reparable); 10% vuelve de control a reparación | Supuesto del grupo; se varía en las mejoras. |
| T | 540 min (10:00 a 19:00) | Horario del local. |
| Réplicas | 30 | Un mes de días. Con 30 réplicas el IC usa t(29) = 2,045. |

Usamos triangular porque de cada tarea solo conocemos un mínimo, un valor más común y un máximo, y
no tenemos datos históricos para ajustar otra distribución.

**Capacidad teórica** (sirve para validar la simulación y para la prueba de carga). Por el retrabajo, a
reparación entra 0,85·λ / 0,90 = **0,944·λ**:

| Estación | Capacidad | λ en que ρ = 1 |
|---|---|---|
| Recepción | 60 / 11,67 = 5,14 equipos/h | 5,14 clientes/h |
| Reparación | 3 técnicos × 1 equipo/h = 3 equipos/h | 3 / 0,944 = **3,18 clientes/h** |
| Control | 60 / 11,5 = 5,22 equipos/h | 5,22 / 0,944 = 5,52 clientes/h |

## 4. Modelo económico

| Supuesto | Valor |
|---|---|
| Precio promedio por reparación | $60.000 (mezcla de baterías, pantallas, pines) |
| Repuesto | ≈ 45% del precio → **margen $33.000** por reparación (SUPUESTO) |
| Días de operación | Lunes a sábado: 26 días/mes, 9 h/día |

| Costo mensual | Monto |
|---|---|
| 3 técnicos × $750.000 | $2.250.000 |
| 2 personas (recepción y control) × $600.000 | $1.200.000 |
| Arriendo (SUPUESTO) | $800.000 |
| Luz, internet, herramientas | $300.000 |
| **Total** | **$4.550.000** |

- Punto de equilibrio: 4.550.000 / 33.000 ≈ 138 reparaciones/mes = 0,59 reparaciones/h.
- Como solo el 85% se repara: **λ mínimo = 0,59 / 0,85 ≈ 0,70 clientes/h**.
- λ elegido = 1,5 clientes/h (≈ 13,5 clientes/día).

Quedan fuera: cobro de diagnóstico al 15% no reparable, costo del retrabajo (repuesto adicional) y
cotizaciones del empleador (sueldos en bruto).

**IVA.** El precio de $60.000 se toma neto de IVA. Si lo incluyera, el margen neto bajaría a ≈ $27.700
por reparación, el λ mínimo subiría a ≈ 0,82 clientes/h y la utilidad del caso base (sección 6) sería
≈ $3,5 M al mes: el negocio seguiría siendo rentable.

Fuentes de precios y sueldos: ver sección 11.

## 5. Implementación

| Archivo | Qué hace |
|---|---|
| `simulacion.py` | Red CIW, indicadores (W, Wq, L, Lq, ρ), modelo de un día y de mes continuo, economía. Genera el caso base. |
| `prueba_carga.py` | Paso 7: sube λ de 1,5 a 5 clientes/h con 3 técnicos. |
| `mejoras.py` | Paso 8: compara alternativas en dos escenarios de demanda. |
| `etapas.py` | Límite de operación de las dotaciones con media jornada (plan por etapas). |
| `graficos.py` | Gráficos en `graficos/` a partir de los CSV. |
| `generar_capturas.py` | Corre los tres scripts y guarda la salida de consola como texto e imagen en `capturas/`. |

### Decisiones de diseño

**Dos modelos de horizonte.**
- *Un día* (`simular_dia`): el local abre vacío y la simulación se corta a las 19:00. Es el caso base
  original (simulación terminal, sin warm-up).
- *Mes continuo* (`simular_mes`): 26 días hábiles seguidos; los equipos que quedan al cierre siguen
  en el local al otro día (la noche es solo una pausa). Se agregó porque el modelo de un día **no puede
  mostrar saturación**: cada día parte vacío, así que aunque la demanda supere la capacidad, ρ nunca
  llega a 1 (ver sección 7). En la realidad los equipos pendientes se arrastran al día siguiente.

**Cálculo de ρ.** Al simular el mes por tramos diarios, el `server_utilisation` de CIW cuenta dos veces
el servicio que está en curso al cierre de cada día, y ρ llegaba a 1,05. Por eso ρ se calcula desde
los registros: tiempo ocupado (servicios terminados más la parte ya hecha de los que están en curso)
dividido por s × duración. En el modelo de un día este cálculo coincide con el de CIW (diferencia
máxima 1×10⁻¹⁶ en las 30 réplicas).

**W y Wq** de cada estación son el promedio de los pasos terminados por ella. **L y Lq** son el
promedio en el tiempo del número de equipos en la estación y en su fila, contando también lo que llevan
los equipos que siguen dentro al final; en el mes continuo coinciden con la Ley de Little
(L = λ_efectiva · W). Aplicar Little solo a los pasos terminados las subestima en el modelo de un día.

**W del sistema** se calcula solo con los equipos que ya salieron del local: los que siguen dentro al
final no tienen su tiempo completo. `W_sistema` promedia todos los que salieron (incluido el 15% no
reparable, que solo pasa por recepción) y `W_reparados`, solo los equipos entregados después de control.

**Técnico de media jornada.** En cada cambio de turno CIW retira a todos los servidores y crea los del
turno nuevo. Con `preemption=False` los técnicos ocupados terminan su equipo mientras el turno nuevo
ya trabaja, y llegaban a 7 técnicos a la vez. Por eso se usa `preemption="resume"`: el equipo en curso
lo retoma un técnico del turno nuevo desde donde quedó. CIW guarda un registro por cada tramo de un
servicio interrumpido, y los indicadores suman los tramos.

**Indicadores agregados:** equipos pendientes al cierre y % de equipos entregados el mismo día en que
llegaron. Son las medidas que entiende el dueño del local.

### Cambios respecto al avance del grupo (pasos 1 a 6)

El código original está en [`docs/avance_trabajo2.md`](docs/avance_trabajo2.md). Ningún cambio altera los
resultados del caso base salvo el W del sistema y L y Lq (cambios 9 y 10): con las mismas semillas,
`python simulacion.py` da exactamente las demás cifras de la tabla del paso 6.

| # | Cambio en `simulacion.py` | Motivo |
|---|---|---|
| 1 | `crear_red()` acepta servidores por estación, probabilidad de retrabajo y tiempos de reparación como parámetros | Para simular las mejoras sin duplicar código |
| 2 | Técnico de media jornada con `ciw.Schedule` y `preemption="resume"` (por ejemplo, `tecnicos=3.5` = 3 + 1 de 14:30 a 19:00) | Alternativa de mejora con costo intermedio. Sin `preemption`, el cambio de turno daba capacidad extra |
| 3 | Probabilidades de ruteo como `float` | CIW 3.2.7 rechaza enteros en la matriz de ruteo |
| 4 | Nueva función `simular_mes()`: 26 días seguidos, los pendientes pasan al día siguiente | El modelo de un día no muestra la saturación (sección 7) |
| 5 | ρ calculado desde los registros (`utilizacion()`) en vez de `server_utilisation` de CIW | Al simular por tramos, CIW contaba dos veces el servicio en curso y ρ salía 1,05. En el modelo de un día ambos cálculos coinciden (diferencia 1×10⁻¹⁶) |
| 6 | Nuevos indicadores: pendientes al cierre, % entregado el mismo día y pendientes día 1 / día 26 / máximo | Medidas para la prueba de carga y para el dueño del local |
| 7 | Funciones de economía: `costos_mensuales()` y `utilidad_mensual()` | Comparar alternativas en plata con los supuestos del paso 4 |
| 8 | `resumir()` separada de `correr_escenario()` y nuevo `correr_mes()` | Reutilizar el cálculo de media e IC 95% en ambos modelos |
| 9 | W del sistema solo con los equipos que salieron, y nuevo `W_reparados` | El cálculo anterior contaba como salida a los equipos que seguían en el local (71,56 en vez de 78,06 min en el caso base) |
| 10 | L y Lq como promedio en el tiempo | Little aplicado solo a los pasos terminados subestimaba (L reparación 1,12 en vez de 1,22 en el caso base) |

### Criterios usados

Estos criterios los fijamos como grupo; no vienen del enunciado.

| Para qué | Criterio |
|---|---|
| Límite teórico de demanda | λ en que ρ de la estación más cargada llega a 1 (cálculo de capacidad, confirmado con el mes continuo) |
| Límite de operación recomendado | Mayor λ que cumple las dos condiciones: (a) los pendientes al cierre no crecen entre el día 1 y el día 26, y (b) al menos el 70% de los equipos reparados se entrega el mismo día |
| Cuello de botella | Primera estación en llegar a ρ ≈ 1 al subir λ |
| Comparar mejoras | Primero el servicio (W sistema, % entregado el mismo día, pendientes al día 26 y λ máximo teórico); después la utilidad mensual. Si dos alternativas dan un servicio parecido, gana la más barata |
| Diferencias significativas | Se consideran reales solo si los IC 95% no se traslapan; por ejemplo, los reparados por día de las alternativas del mismo escenario quedan dentro del ruido |
| Escenario de crecimiento | λ = 3 clientes/h (el doble del actual): queda bajo el límite teórico (3,18) pero sobre el de operación (2,75), así que es donde una mejora tiene sentido |

**Sobre las capturas.** Las imágenes de `capturas/` muestran la salida real de cada script (el texto
también queda en `capturas/*.txt`), pero las dibuja el código (`generar_capturas.py`): no son capturas
de pantalla. Como evidencia adicional, en la presentación se incluye una captura real de la terminal
corriendo `python prueba_carga.py`.

## 6. Resultados del caso base

λ = 1,5 clientes/h, 3 técnicos, modelo de un día, 30 réplicas.

| Indicador | Recepción | Reparación | Control |
|---|---|---|---|
| Wq | 2,51 ± 0,84 | 1,50 ± 1,02 | 1,18 ± 0,36 |
| W | 14,28 ± 1,01 | 59,28 ± 3,26 | 12,73 ± 0,48 |
| Lq | 0,07 ± 0,03 | 0,05 ± 0,03 | 0,03 ± 0,01 |
| L | 0,35 ± 0,05 | 1,22 ± 0,16 | 0,24 ± 0,04 |
| ρ | 0,28 ± 0,03 | 0,39 ± 0,04 | 0,22 ± 0,03 |

- W sistema: 78,06 ± 5,49 min (equipos que salieron antes de las 19:00, incluido el 15% no reparable).
  Un equipo reparado pasa 90,38 ± 4,58 min en el local; en el mes continuo, 100,3 ± 1,7 min, porque el
  modelo de un día no cuenta los equipos que quedan para el día siguiente.
- Reparados por día: 9,37 ± 1,43. Pendientes al cierre: 1,97 ± 0,53 equipos.

**Qué significan para el local.** En reparación hay en promedio 1,22 celulares (L) y casi nunca uno
esperando técnico (Lq = 0,05): con ρ = 0,39 los técnicos están ocupados el 39% de la jornada.
Recepción es donde más se espera (Wq = 2,5 min), pero la fila es corta (Lq = 0,07). Control tarda
12,7 min por equipo, contando la espera (W).

![Salida caso base](capturas/01_caso_base.png)

**Validación contra el cálculo teórico.**

| Indicador | Teórico | Un día | Mes continuo |
|---|---|---|---|
| ρ recepción | 0,29 | 0,28 | 0,29 |
| ρ reparación | 0,47 | 0,39 | 0,46 |
| ρ control | 0,27 | 0,22 | 0,26 |
| Reparados/día | 0,85 × 1,5 × 9 = 11,5 | 9,37 | 11,20 |

El modelo de mes continuo coincide con la teoría. El de un día da valores más bajos porque el local
parte vacío y los ~2 equipos que llegan en la última hora no se terminan antes de las 19:00 (en la
práctica se terminan al día siguiente).

**Economía del caso base.** Con el mes continuo: 11,20 × 26 × $33.000 = $9,61 M de margen,
– $4,55 M de costos = **utilidad ≈ $5,06 M al mes**. El modelo de un día da $3,49 M, pero subestima
porque no cuenta los equipos que se terminan al otro día. La utilidad real debería estar entre ambas
cifras, más cerca de $5 M; ninguna incluye cotizaciones del empleador ni impuestos. El negocio sigue
dando ganancia mientras el margen por reparación sea de al menos $15.625 (4.550.000 / (11,20 × 26)),
es decir, aunque el repuesto llegue al 74% del precio.

Con λ = 1,5 el sistema tiene holgura: ninguna estación pasa de ρ = 0,5 y las esperas son cortas.

## 7. Prueba de carga (límites máximos)

Se sube λ de 1,5 a 5 clientes/h con 3 técnicos, 30 réplicas por punto, con ambos modelos.

![Salida prueba de carga](capturas/02_prueba_carga.png)

**Mes continuo (3 técnicos):**

| λ (clientes/h) | ρ reparación | Wq reparación (min) | W sistema (min) | % entregado mismo día | Pendientes día 1 → día 26 |
|---|---|---|---|---|---|
| 1,5 | 0,46 | 4,8 | 88 | 82% | 2,0 → 2,5 |
| 2,0 | 0,63 | 12,5 | 96 | 80% | 3,1 → 3,2 |
| 2,5 | 0,78 | 34,6 | 121 | 75% | 4,5 → 4,9 |
| 2,75 | 0,86 | 61,6 | 146 | 70% | 6,0 → 6,9 |
| 3,0 | 0,93 | 128,2 | 210 | 57% | 6,1 → 11,8 |
| 3,25 | 0,98 | 363,5 | 429 | 29% | 8,4 → 35,8 |
| 3,5 | 0,99 | 610,3 | 646 | 19% | 8,8 → 72,5 |
| 5,0 | 1,00 | 2.238,8 | 2.040 | 5% | 19,0 → 364,4 |

![ρ por estación](graficos/01_rho_vs_lambda.png)
![Pendientes por día](graficos/03_pendientes_por_dia.png)

**Resultados:**

1. **Cuello de botella: reparación.** Es la primera estación que llega a ρ ≈ 1, en λ ≈ 3,2 clientes/h,
   como predice el cálculo de capacidad (3,18). La siguiente es recepción, que llega a ρ = 0,96 con
   λ = 5. Control nunca limita: su ρ se estanca en 0,57 porque solo recibe lo que reparación alcanza a
   terminar.
2. **El modelo de un día no muestra la saturación.** Con λ = 5, ese modelo da ρ reparación = 0,90 y
   Wq = 54 min, mientras que el mes continuo da ρ = 1,00 y Wq = 2.239 min (más de 4 días hábiles de
   espera). Lo que delata la saturación en el modelo de un día son los pendientes al cierre, que suben
   de 2 a 19.

   ![Wq: un día vs mes](graficos/02_wq_reparacion_vs_lambda.png)

3. **Demanda máxima.** Definimos dos límites:
   - *Límite teórico de saturación:* **3,18 clientes/h** (ρ reparación = 1). Sobre esto los pendientes
     crecen sin parar: con 3,25/h pasan de 8 a 36 en un mes.
   - *Límite de operación recomendado:* **≈ 2,75 clientes/h (≈ 25 clientes/día)**. Criterios que
     fijamos como grupo: los pendientes no deben crecer durante el mes y al menos el 70% de los equipos
     debe entregarse el mismo día. Con 2,75/h se cumple justo: se entrega el mismo día el 69,6% ± 1,9
     (el IC incluye el 70%) y los pendientes pasan de 6,0 ± 1,4 a 6,9 ± 1,9 (los IC se traslapan: no
     hay evidencia de que crezcan). Con 3,0/h
     ya no: los pendientes se duplican en el mes y solo el 57% se entrega el mismo día.
4. **Máximo de reparaciones.** Con 3 técnicos el local no entrega más de ~24 equipos al día, por mucho
   que suba la demanda (27 horas-técnico ÷ 1 h por reparación × 0,9 que pasa control).

![% entregado el mismo día](graficos/04_pct_mismo_dia_vs_lambda.png)

## 8. Mejoras

Se evaluaron dos escenarios con el modelo de mes continuo (30 réplicas):

- **Escenario A – demanda actual (1,5 clientes/h).** La prueba de carga mostró holgura (ρ reparación
  0,46). Pregunta: ¿sobran técnicos?
- **Escenario B – crecimiento (3 clientes/h, el doble).** Con 3 técnicos el sistema queda en ρ = 0,93,
  apenas bajo el límite. Pregunta: ¿qué mejora conviene?

Alternativas:
- **Técnico de media jornada:** uno más de 14:30 a 19:00, modelado con un turno de CIW
  (`ciw.Schedule`). Sueldo a la mitad: $375.000 (SUPUESTO).
- **Bajar el retrabajo de 10% a 3%:** por ejemplo con un checklist de prueba en el puesto del técnico
  (SUPUESTO; costo $0). Se prueba también con un costo en tiempo de +5 min por reparación.

![Salida mejoras](capturas/03_mejoras.png)

### Escenario A (λ = 1,5)

| Alternativa | Wq reparación (min) | W sistema (min) | % mismo día | λ máx. teórico | Costos | Utilidad |
|---|---|---|---|---|---|---|
| A0 Caso base: 3 técnicos | 4,8 ± 0,8 | 88 ± 2 | 82% | 3,18/h | $4.550.000 | $5.059.600 |
| A1 2 técnicos | 31,0 ± 4,2 | 110 ± 4 | 77% | 2,12/h | $3.800.000 | $5.843.700 |
| A2 2 técnicos + 1 media jornada | 14,6 ± 1,7 | 97 ± 2 | 82% | 2,65/h | $4.175.000 | $5.483.000 |

![Escenario A](graficos/05_mejoras_escenario_A.png)

Con la demanda actual **sobra un técnico**. Las tres alternativas reparan lo mismo (~11,2 por día;
la diferencia está dentro del ruido), así que la utilidad cambia solo por el costo.
- A1 (2 técnicos) es la más barata: ahorra $750.000 al mes (la simulación da +$784.100; el resto es
  ruido de los ingresos), pero Wq sube a 31 min y el margen de crecimiento es chico: satura con
  λ = 2,12/h, solo 41% sobre la demanda actual.
- **A2 (2 técnicos + media jornada) mantiene la entrega el mismo día del caso base** (82%) y ahorra
  $375.000 al mes (la simulación da +$423.400; el resto es ruido de los ingresos). Un equipo reparado
  tarda ~11 min más (112 ± 2 en vez de 100 ± 2) y la espera en reparación sube de 5 a 15 min. Su
  límite teórico es 2,65/h, y el de operación, ≈ 2,25/h (sección 9).

### Escenario B (λ = 3,0)

| Alternativa | Wq reparación (min) | W sistema (min) | % mismo día | Pendientes día 26 | λ máx. teórico | Utilidad |
|---|---|---|---|---|---|---|
| B0 Sin cambios: 3 técnicos | 128,2 ± 23,9 | 210 ± 22 | 57% | 11,8 | 3,18/h | $14.720.900 |
| B1 3 técnicos + 1 media jornada | 28,6 ± 3,4 | 118 ± 4 | 77% | 5,5 | 3,71/h | $14.329.400 |
| B2 4 técnicos | 10,6 ± 1,2 | 101 ± 2 | 79% | 5,9 | 4,24/h | $14.184.300 |
| B3 Retrabajo 3% | 52,5 ± 8,1 | 130 ± 7 | 73% | 7,0 | 3,42/h | $14.623.000 |
| B4 Retrabajo 3% con +5 min por reparación | 158,1 ± 44,9 | 227 ± 39 | 55% | 14,4 | 3,16/h | $14.542.700 |
| B5 3 técnicos + media jornada + retrabajo 3% | 20,6 ± 2,0 | 104 ± 2 | 80% | 4,8 | 3,99/h | $14.622.000 |

![Escenario B](graficos/06_mejoras_escenario_B.png)

- **En plata las alternativas casi no se diferencian.** Con λ = 3 todas reparan ~22,5 equipos al día
  (lo que llega), así que la utilidad cambia solo por el costo. B0 aparece con la mayor utilidad, pero
  ese número es optimista: el modelo no incluye clientes que se van por la demora, y con B0 el 43% de
  los equipos no se entrega el mismo día. Además B0 queda al borde del colapso: con 3,25/h (+8% de
  demanda) los pendientes llegan a 36.
- **B1 (media jornada) es la mejora más eficiente por peso invertido:** por $375.000 al mes, W baja de
  210 a 118 min, el % entregado el mismo día sube de 57% a 77% y el límite teórico sube a 3,71/h (el de
  operación, a ≈ 3,25/h; sección 9). B2 (4.º técnico completo) da mejor servicio (101 min, 79%), pero
  cuesta el doble.
- **Bajar el retrabajo solo conviene si no alarga la reparación.** B3 (3%, sin costo de tiempo)
  mejora bastante: W 130 min. Pero B4 muestra que si el checklist agrega 5 minutos por reparación,
  no mejora nada: queda igual que B0 (W 227 ± 39 contra 210 ± 22 min, los IC se traslapan) y el
  límite baja de 3,18 a 3,16/h, porque el tiempo extra de los técnicos se come lo que se ahorra en
  retrabajo.
- **B5 combina media jornada y menos retrabajo** y logra casi el mismo servicio que B2 (W 104 contra
  101 min y 80% contra 79% el mismo día; los IC se traslapan) con la mitad del costo extra, siempre que
  el 3% se logre sin costo. Su límite teórico es 3,99/h.

## 9. Conclusiones

1. **¿Cuántos técnicos?** Con la demanda actual (1,5 clientes/h) bastan **2 técnicos + 1 de media
   jornada**: el mismo 82% entregado el mismo día, ~11 min más por equipo reparado y $375.000 más de
   utilidad al mes.
2. **Demanda máxima.** Con 3 técnicos el límite teórico es 3,18 clientes/h y el de operación
   recomendado ≈ 2,75 clientes/h (~25 al día), justo en el borde del criterio del 70%. El cuello de botella es **reparación**; después
   recepción (5,14/h).
3. **¿Da ganancia?** Sí. La utilidad del caso base es ≈ $5 M al mes con margen supuesto de $33.000 por
   reparación (≈ $3,5 M si solo se cuentan los equipos terminados el mismo día).
4. **Si la demanda se duplica,** la mejora recomendada es agregar un **técnico de media jornada**, y
   bajar el retrabajo solo si se logra sin alargar la reparación. Esa mejora se justifica por el
   servicio (entrega el mismo día), no por más reparaciones: el local ya repara todo lo que llega.
   Si además el retrabajo baja a 3% sin costo (B5), el servicio queda casi igual al de un 4.º técnico
   completo.
5. **Un plan por etapas:** se parte con 2 + media jornada y se pasa a 3 + media jornada cuando la
   demanda supere ~2,25 clientes/h. Con 2 + media jornada y 2,25/h se entrega el mismo día el
   70,7% ± 2,9; con 2,5/h, solo el 58,2% ± 4,0 y los pendientes suben de 4,9 a 11,0. Con 3 + media
   jornada el límite de operación llega a ≈ 3,25/h (72,5% ± 1,6 el mismo día; `etapas.py`). La estrategia es la misma (media jornada en la tarde), solo cambia
   el número de técnicos de planta.

## 10. Supuestos y limitaciones

- **Demanda constante** durante el día (sin horas punta) y sin variación entre días. Con horas punta,
  el límite de operación real sería más bajo.
- **Sin abandono:** el modelo supone que ningún cliente se va por la demora. Esto favorece a las
  alternativas con menos personal.
- **Supuestos económicos sin dato real:** margen del 55% ($33.000), arriendo, sueldo de media jornada
  a la mitad y costo $0 del checklist de retrabajo.
- **No se cobra** el diagnóstico de los no reparables ni el retrabajo, y no se cuenta el repuesto extra
  del retrabajo.
- **Sueldos en bruto**, sin cotizaciones del empleador ni impuestos.
- **Sin datos históricos:** las distribuciones triangulares se basan en mínimo, moda y máximo
  estimados por el grupo.
- **Esperas sobre la saturación:** W y Wq de cada estación se calculan con los pasos terminados, así
  que con λ sobre 3,18 las esperas reales son mayores que las de las tablas.
- **Modelo de un día:** solo cuenta los equipos que alcanzan a salir antes de las 19:00, por eso sus
  tiempos y reparados quedan bajo los del mes continuo.
- **Criterio de los pendientes:** compara el día 26 con el día 1, que parte vacío, así que los
  pendientes suben un poco aunque el sistema esté estable. El criterio que define el límite es el
  del 70% entregado el mismo día.

## 11. Cómo reproducir

En Windows, abrir la terminal en la carpeta del repositorio. Se requiere Python 3.10 o superior.

```bash
pip install -r requirements.txt     # ciw==3.2.7, matplotlib, pillow
python simulacion.py                # caso base        -> resultados/caso_base.csv
python prueba_carga.py              # paso 7 (~10 s)   -> resultados/carga_*.csv
python mejoras.py                   # paso 8           -> resultados/mejoras.csv
python etapas.py                    # plan por etapas  -> resultados/etapas.csv
python graficos.py                  # gráficos         -> graficos/*.png
python generar_capturas.py          # capturas         -> capturas/*.png y *.txt
```

Las semillas son fijas (réplica *i* usa `ciw.seed(i)`), así que los resultados son reproducibles.
Probado con CIW 3.2.7 en Python 3.10 y 3.13.

### Fuentes

- Precio cambio de pantalla ($50.000 a $200.000): https://www.2x3.cl/p/precios-cambio-pantalla-celular
- Cambio de batería iPhone en servicio autorizado ($54.990 a $79.990 + $9.990 análisis): https://www.meganoticias.cl/tendencias/482130-cuanto-vale-cambiar-bateria-iphone-precio-servicio-tecnico-apple-pdp-14-4-2025.html
- Técnico en reparación de celulares $750.000 (Maipú): https://cl.computrabajo.com/ofertas-de-trabajo/oferta-de-trabajo-de-tecnico-en-reparacion-de-celulares750000maipu-en-santiago-maipu-0EB26CD7611961E261373E686DCF3405
- Sueldo medio técnico en reparación $655.961: https://cl.computrabajo.com/salarios/tecnicoa-en-reparacion
- Sueldo mínimo (base $553.553): https://www.bloomberglinea.com/latinoamerica/chile/la-fecha-para-aumento-del-salario-minimo-en-chile-este-2026-ya-esta-definida/
- CIW: https://github.com/CiwPython/Ciw

## 12. Flujo de trabajo en GitHub

Repositorio: https://github.com/varofr/simulacion-servicio-tecnico

Cada paso se trabajó en su propia rama y se unió a `main` con un Pull Request: caso base (#1), prueba
de carga (#2), mejoras (#3), gráficos (#4) e informe con prompts (#5).

El detalle de los prompts usados está en [`prompts.md`](prompts.md). El avance original del grupo
(pasos 1 a 6) está en [`docs/avance_trabajo2.md`](docs/avance_trabajo2.md).
