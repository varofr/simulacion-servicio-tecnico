# Detalle de prompts usados

Entregable obligatorio del Trabajo 2. Se registran los prompts en el orden en que se usaron, la
herramienta y qué se hizo con la respuesta.

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5, con acceso a la carpeta del ramo y a una
terminal para correr el código.

> Cada integrante debe agregar aquí los prompts que usó en su parte (pasos 1 a 6 y presentación).

---

## Sesión 1 – 29-11-2026: revisión del avance, prueba de carga, mejoras e informe

### Prompt 1 – Revisión del avance y ruta de trabajo
> tengo que resolver el siguiente trabajo, tienes las clases en la carpeta de contexto que te di,
> aunque puede que falten algunas cosas, además mis compañeros avanzaron y llevan lo siguiente,
> dijeron algo de descargar "ciw", de las cosas que dijo el profesor eran: -python ciw
> -problemática: 2 colas serie, 3 paralelo -debe repasar un problema real - no resuelto por fórmula
> -definir y justificar parámetros (mu, lambda), T -modelar y obtener datos (simular) T, M, Ty, My
> -definir y justificar mejoras -simular nuevo escenario. dicho esto, tengo que descargar ciw, y para
> lo demás comprueba qué es lo que se lleva actualmente y definir una ruta para comenzar a trabajar
> e ir dejándolo listo

Adjuntos: enunciado del Trabajo 2 (PDF) y `avance_trabajo2.md` (pasos 1 a 6 del grupo).

**Qué hizo la IA:** leyó el enunciado, instaló CIW 3.2.7 y corrió el código del grupo (reprodujo
exactamente los resultados del paso 6), cruzó los requisitos con el avance e hizo un barrido rápido
de λ. Detectó que (1) con un modelo de un día ρ nunca llega a 1, así que el límite hay que medirlo
con los equipos pendientes al cierre, y (2) agregar un 4.º técnico con λ = 1,5 no se justifica
porque ρ = 0,39.

**Qué decidimos:** medir el límite con dos modelos (un día y mes continuo de 26 días).

### Prompts 2 a 5 – Repositorio GitHub y ramas
> ahora creé la carpeta trabajo 2, para inicializarla en github cómo era?
>
> para ingresar el .md de mi compañero cómo lo hago?
>
> ahora cuáles son los pasos a seguir, y lo ideal sería ir trabajando en ramas para ir teniendo ordenado

**Qué hizo la IA:** dio los comandos de `git init`, `remote` y `push`, y los corrigió cuando se
corrieron en Git Bash en vez de PowerShell. Propuso una rama por paso (`feature/caso-base`,
`feature/prueba-carga`, `feature/mejoras`, `feature/graficos`, `docs/readme-prompts`) con Pull
Request a `main`.

### Prompt 6 – Desarrollo de pasos 7 y 8, gráficos e informe
> comienza con el trabajo, puedes hacer el pip install de ciw también e ir registrando todo con
> pantallazos de los resultados obtenidos para ir haciéndolo de la manera correcta e ir redactando
> el informe con las partes que van en cada sección

**Qué hizo la IA:**
- Generalizó `simulacion.py` (número de servidores por estación, retrabajo, técnico de media jornada
  con `ciw.Schedule`) sin cambiar los resultados del caso base, y agregó `simular_mes()`.
- Encontró que `server_utilisation` de CIW cuenta dos veces el servicio en curso al simular por tramos
  (ρ = 1,05). Lo reemplazó por un cálculo desde los registros y verificó que coincide con CIW en el
  modelo de un día.
- Escribió `prueba_carga.py`, `mejoras.py`, `graficos.py` y `generar_capturas.py`, los corrió y
  redactó el `README.md` con las cifras de los CSV.

**Revisión del grupo:** pendiente. Verificar los supuestos marcados como SUPUESTO (sueldo de media
jornada, retrabajo 3% sin costo) y los criterios del límite de operación (≥ 70% entregado el mismo
día, pendientes que no crecen).

---

## Sesión 2 – 02 y 03-12-2026: correcciones puntuales e informe

### Prompt 1 – Turno de media jornada (resumido)
> Revisa si el cambio de turno agrega técnicos de más en la simulación.

**Qué hizo la IA:** comprobó que CIW mantenía técnicos ocupados mientras iniciaba el turno nuevo,
lo que aumentaba la capacidad de forma incorrecta.

**Qué decidimos:** usar `preemption="resume"` y actualizar solo los resultados afectados.

### Prompt 2 – Cálculo de indicadores (resumido)
> Comprueba los cálculos de W del sistema, L y Lq.

**Qué hizo la IA:** revisó las fórmulas y detectó que algunos equipos pendientes alteraban los
promedios del caso base.

**Qué decidimos:** calcular W con equipos que salieron y L y Lq como promedios en el tiempo.

### Prompt 3 – Coherencia del informe (resumido)
> Verifica que las tablas y conclusiones usen los resultados corregidos.

**Qué hizo la IA:** comparó las cifras principales del informe con los CSV y señaló las diferencias
relacionadas con las correcciones.

**Qué decidimos:** cambiar únicamente las cifras y conclusiones inconsistentes y enviarlas al grupo
mediante el pull request #6.

---

## Sesión 3 – 03-12-2026: revisión de la presentación

### Prompt 1 – Validar cifras (resumido)
> Comprueba que las cifras de la presentación coincidan con el informe.

**Qué hizo la IA:** comparó los valores principales de las tablas y gráficos con los resultados
corregidos.

**Qué decidimos:** ajustar solo las diapositivas que tenían cifras desactualizadas.

### Prompt 2 – Duración de la defensa (resumido)
> Calcula la duración del guion y señala qué partes se pueden acortar.

**Qué hizo la IA:** estimó una duración cercana a 24 minutos e identificó explicaciones repetidas.

**Qué decidimos:** resumir esas partes para dejar tiempo a las preguntas del profesor.

---

## Sesión 4 – 28-11-2026: problema, red y parámetros

### Prompt 1 – Definir el problema (reconstruido)
> Describe el problema real del servicio técnico y el objetivo de la simulación.

**Qué hizo la IA:** redactó una descripción breve del servicio y de la acumulación de equipos en
horas de alta demanda.

**Qué decidimos:** simular el equipo que deja cada cliente y medir cuántos técnicos se necesitan.

### Prompt 2 – Diseñar la red de colas (reconstruido)
> Modela recepción, reparación y control como una red de colas.

**Qué hizo la IA:** propuso tres estaciones en serie, tres técnicos en reparación y un retorno desde
control cuando una reparación falla.

**Qué decidimos:** usar la ruta recepción → reparación → control, con salida de equipos no reparables
y retrabajo desde control.

### Prompt 3 – Justificar los parámetros (reconstruido)
> Propón valores simples para λ, μ y T, y justifica cada uno.

**Qué hizo la IA:** organizó las tasas de llegada, los tiempos de servicio y la jornada de nueve
horas en una tabla.

**Qué decidimos:** usar λ = 1,5 clientes/h, tiempos triangulares o uniformes y T = 540 minutos.

---

## Sesión 5 – 28 y 29-11-2026: economía, implementación y caso base

### Prompt 1 – Modelo económico (reconstruido)
> Calcula los costos, la utilidad y el punto de equilibrio del servicio técnico.

**Qué hizo la IA:** ordenó los sueldos, el arriendo, los gastos y el margen por reparación. Luego
calculó la demanda mínima para cubrir los costos.

**Qué decidimos:** trabajar con un margen de $33.000 por reparación y un costo mensual de $4.550.000.

### Prompt 2 – Implementar en CIW (reconstruido)
> Crea en Python y CIW la red de colas definida por el grupo.

**Qué hizo la IA:** construyó las distribuciones, los servidores y la matriz de ruteo. También dejó
semillas fijas para repetir la simulación.

**Qué decidimos:** usar CIW 3.2.7 y separar la creación de la red del cálculo de resultados.

### Prompt 3 – Simular el caso base (reconstruido)
> Simula 30 réplicas y resume W, Wq, L, Lq y utilización.

**Qué hizo la IA:** ejecutó el caso base y resumió los indicadores con su media e intervalo de
confianza del 95%.

**Qué decidimos:** usar estos resultados como referencia para la prueba de carga y las mejoras.

---

## Sesión 6 – fecha no registrada: preparación y desarrollo del caso base

### Prompt 1 – Interpretar el enunciado (resumido)
> Explica qué pide el Trabajo 2 y cómo podemos abordarlo.

**Qué hizo la IA:** resumió los requisitos y explicó qué características evitan que el modelo se
resuelva fácilmente con fórmulas.

**Qué decidimos:** elegir un problema con servicios no exponenciales y retrabajo.

### Prompt 2 – Plan de trabajo (resumido)
> Divide el trabajo en ocho pasos concretos.

**Qué hizo la IA:** ordenó el avance en problema, red, parámetros, economía, código, indicadores,
prueba de carga y mejora.

**Qué decidimos:** usar esos pasos para repartir y controlar el avance.

### Prompt 3 – Ejemplo de clases (resumido)
> Interpreta el ejemplo de la pizarra y explica cómo aplicarlo al trabajo.

**Qué hizo la IA:** explicó la relación entre costos, tasa de llegada, servidores paralelos y flujos
que vuelven o saltan etapas.

**Qué decidimos:** usar la lógica del ejemplo sin repetir el mismo negocio.

### Prompt 4 – Condiciones del problema (resumido)
> Indica qué condiciones debe cumplir el problema antes de presentarlo al grupo.

**Qué hizo la IA:** preparó una lista breve para comprobar la red, los servidores, el retrabajo y
la justificación económica.

**Qué decidimos:** modelar un servicio técnico de celulares con recepción, reparación y control.

### Prompt 5 – Alcance y entregables (resumido)
> Organiza la sesión y confirma cuáles son los entregables.

**Qué hizo la IA:** priorizó los primeros cinco pasos e identificó el repositorio, los prompts y la
presentación como entregables.

**Qué decidimos:** documentar el avance principal en el README.

### Prompt 6 – Parámetros y economía (resumido)
> Busca referencias de precios y sueldos en Chile para justificar el modelo.

**Qué hizo la IA:** reunió valores de reparaciones y sueldos, y propuso parámetros iniciales para
los costos, las llegadas y los tiempos de servicio.

**Qué decidimos:** usar $60.000 por reparación, margen de $33.000 y λ = 1,5 clientes/h.

### Prompt 7 – Verificar los cálculos (resumido)
> Revisa los cálculos e identifica los supuestos que debemos defender.

**Qué hizo la IA:** recalculó las medias, ocupaciones y costos. Corrigió el mes a 26 días e indicó
qué valores no tenían una fuente directa.

**Qué decidimos:** usar 234 horas mensuales, λ mínimo de 0,70 clientes/h y declarar los supuestos.

### Prompt 8 – Código del caso base (resumido)
> Ayuda a implementar el caso base en CIW y estima el trabajo restante.

**Qué hizo la IA:** estructuró la red, las 30 réplicas y el cálculo de W, Wq, L, Lq, ρ e intervalos
de confianza.

**Qué decidimos:** usar el script como base para los pasos siguientes y dejar las preguntas de
defensa fuera del README.

### Prompt 9 – Errores de ejecución (resumido)
> Revisa el error del script y el problema de importación de CIW.

**Qué hizo la IA:** detectó código duplicado y un intérprete distinto entre VS Code y la terminal.

**Qué decidimos:** limpiar el archivo y seleccionar el entorno correcto de Python.

### Prompt 10 – Analizar el caso base (resumido)
> Compara los resultados del caso base con los cálculos teóricos.

**Qué hizo la IA:** comprobó los valores de utilización y tiempo de reparación, y explicó las
diferencias producidas por el inicio y cierre de la jornada.

**Qué decidimos:** explicar el efecto del horizonte terminal al interpretar los resultados.

### Prompt 11 – Documento de avance (resumido)
> Ordena el avance, el código y las tareas pendientes en un documento breve.

**Qué hizo la IA:** organizó el problema, la red, los parámetros, la economía, los resultados y los
pendientes en `avance_trabajo2.md`.

**Qué decidimos:** compartir ese documento con el grupo como base de coordinación.

---

## Pasos 1 a 6 y otras sesiones

Los prompts marcados como reconstruidos se redactaron de forma breve a partir de las tareas del
proyecto. Deben reemplazarse si se conserva el texto original de las conversaciones con la IA.
Si alguna parte se hizo sin IA, debe indicarse expresamente en esta sección.
