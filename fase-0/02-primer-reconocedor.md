# Fase 0 / 02 — Primer reconocedor determinista

2026-12-05. Ejecución local de desarrollo, sin entrenamiento. Se emplearon extractos normalizados de ecuaciones de SIR y Workforce del corpus MF-02 (SDXorg/test-models, commit 21aab02739dc5187bc9564e4d3de14e575905d2f), no bytes originales. La referencia provisional procede de la anotación anterior, commit 6bb2e91172621173ea8297be6aa3a1716c6a5881; no es un gold independiente.

Se implementó un parser restringido, grafo dirigido tipado (NetworkX 3.6.1) y verificación racional simbólica (SymPy 1.14.0). P01 exige un flujo entrante y otro saliente por stock. P03 añade ley de salida S/T con parámetro explícito positivo en escenario nominal. La inicialización S(0)=u(0)T se verifica por separado. Se preservan extremos materiales globales y nombres originales, sin usar los nombres para inferir roles. Lookup se conserva opaco, salvo evaluación en nudo exacto para inicialización.

| Modelo | P01 núcleo | P03 núcleo | P03 inicialización conforme |
|---|---:|---:|---:|
| SIR | 1 | 1 | 0 |
| Workforce | 3 | 2 | 0 |

| Patrón | Stock | Entrada | Salida | Tiempo | Inicial real | Inicial del patrón |
|---|---|---|---|---|---:|---:|
| P01/P03 | Infectious | Succumbing | Recovering | Duration | 5 | 15/2 |
| P01/P03 | Rookies | Hiring | Maturation | Maturation Time | 5 | 75/2 |
| P01/P03 | Experts | Maturation | Departure | Average Tenure | 50 | 35/3 |
| P01 | Task Backlog | Task Arrival | Task Completion | — | — | — |

Siete tuplas de roles coinciden con la referencia provisional: TP=7, FP=0, FN=0. No interpretar como F1 de generalización. Las tres P03 son variantes de núcleo, no coincidencias completas. No hay positivos reales completos de P03 en este piloto.

Controles de ingeniería: una modificación de Recovering que introduce dependencia adicional de Susceptible elimina P03; cambiar el estado inicial de Rookies a 37.5 activa la rama inicial_match. No se modificaron los modelos públicos. Se comprobaron extremos de SIR y Hiring/Maturation frente a anotaciones del sketch. Dos ejecuciones generaron el mismo SHA-256 de results.json: bc0c65ebb677f402860107c70f11d72335d7014343b804076f9a9ec665d8ea96.

El código, entradas, referencia, resultados y manifiesto se entregaron en el ZIP local MF_Fase0_02_evidencia.zip. Este commit registra resultados, no incorpora todavía el código local ni ejecuta Actions.

Límites: parser restringido a extractos, no validación integral de unidades, dominios o sketches, no simulación, no VF2 ni matching aproximado. Positividad del tiempo en parámetros nominales, denominadores no nulos. Definiciones operativas todavía pendientes de cotejo de diagramas de Hines. Un anotador, sin prueba independiente ni mediciones de latencia.

Siguiente paso: localizar un positivo público completo de P03 y un caso con una reescritura/auxiliar intermedia, anotarlos antes de ejecutar el mismo matcher. No ampliar arquitectura hasta encontrar un fallo concreto.
