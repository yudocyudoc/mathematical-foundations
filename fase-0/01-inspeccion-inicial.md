# Fase 0 / 01 — Inspección inicial de fuentes y modelos

Fecha: 2026-12-05. Estado: anotación exploratoria manual de un solo revisor; **no es gold standard**. No se ejecutó un matcher, no se calculó F1, no se entrenó ni simuló nada. Las decisiones de correspondencia son propuestas de especificación del piloto, no definiciones nuevas atribuidas a Hines.

## 1. Fuente de patrones

Jim Hines, *Molecules of Structure*, versión 2.03, 130 páginas, copyright 1996–2015. [Documento](https://systemdynamics.org/wp-content/uploads/2021/02/MOLEC2_03.pdf). Se inspeccionó el texto de las páginas indicadas. El servicio de capturas del PDF no permitió visualizar sus imágenes; contrastar los diagramas queda pendiente. La licencia separada de [Molecules software](https://vensim.com/molecules-copyright-and-license/) restringe la reproducción de archivos instalados. No se redistribuyen ni el PDF ni el software ni las fichas originales. Los esquemas siguientes son anotaciones propias de relaciones matemáticas.

| ID provisional local | Nombre publicado | Pág. | Núcleo y roles (notación propia) | Inicialización de la fuente |
|---|---|---:|---|---|
| P01 | Bathtub | 10 | S'=u-v; stock S, entrada u, salida v | libre |
| P02 | Decay | 21 | S'=-v; v=S/T; stock S, salida v, tiempo T | libre |
| P03 | Material Delay | 25 | S'=u-v; v=S/T; stock S, entrada u, salida v, tiempo T | S(0)=u(0)T |
| P04 | Close Gap | 30 | a=(g-x)/T; acción a, meta g, valor x, tiempo T; gap g-x puede ser auxiliar | no tiene estado propio |
| P05 | Smooth (first order) | 31–32 | S'=a; a=(g-S)/T; stock S, acción neta a, meta g, tiempo T | S(0)=g(0) |

Para P02–P05, T>0 para interpretar la constante de tiempo; no inferirlo sólo por el nombre. En P04 una meta cero puede degenerar en una estructura relacionada con drenaje, pero no identifica por sí sola un stock. P05 admite un flujo neto firmado. Una salida explícita con ley opuesta puede tener dinámica equivalente, sin ser una identidad de grafo. La fuente vincula P03 con P02 y P05 con P04; la relación taxonómica no significa que toda instancia de P03 sea una instancia completa de P02 (la entrada lo impide).

## 2. Política inicial de anotación

- Separar concordancia del balance local, ley de flujo, extremos materiales, inicialización y contexto; no emitir una sola etiqueta de igualdad a partir de una igualdad de EDO.
- No convertir flujos de frontera de un subgrafo en flujos externos al modelo: conservar sus extremos originales.
- Un stock puede desempeñar roles en más de un patrón. Conservar roles virtuales (expresiones), aparte de nodos existentes; no inventar una variable fuente.
- Admitir términos simbólicos auxiliares después de una expansión trazable, sin evaluar lookups/estado/retardos como constantes.
- P01 requiere entrada y salida explícitas para esta primera inspección. P02 requiere que la salida sea el único término del balance para la versión completa; cuando hay entradas adicionales, etiquetar sólo ley de drenaje proporcional incrustada. P03 exige incidencia compatible y ley de salida; si la inicialización difiere, registrar variante de núcleo, no coincidencia completa. La interpretación física de retardo de material no se infiere exclusivamente del balance.
- P04 no equivale a cualquier diferencia entre dos valores; requieren acción, unidad de tasa y escala temporal. P05 exige cierre de la dinámica; si cambia orientación o inicialización, registrar diferencia. No tratar la ausencia de evidencia como negativo confirmado.

## 3. Fuente de modelos inspeccionados

Repositorio [SDXorg/test-models](https://github.com/SDXorg/test-models), commit fijo `21aab02739dc5187bc9564e4d3de14e575905d2f`. [Licencia del repositorio](https://github.com/SDXorg/test-models/blob/21aab02739dc5187bc9564e4d3de14e575905d2f/LICENSE): permiso tipo MIT, copyright 2015 The test-models Authors; preservar aviso si se redistribuye código fuente. No se copian archivos originales en esta fase. Se recuperó texto de los siete archivos mediante GitHub; SHA de blob reportado por el conector, no recalculado sobre bytes originales.

| ID | Ruta | Blob |
|---|---|---|
| M01 | samples/teacup/teacup.mdl | 0c692de1deaa83cb0d636d39b64584f1e80c59a6 |
| M02 | samples/SIR/SIR.mdl | 48086fb4b7fd6608cdb71d430e796fb6073eba04 |
| M03 | samples/Lotka_Volterra/Lotka_Volterra.mdl | dddca6c3983329cdb4a67096474895c5c631c74e |
| M04 | samples/Workforce/workforce.mdl | 77370937ebc3da202314ccbc253aa233070f12e0 |
| M05 | samples/simple_harmonic_oscillator/simple_harmonic_oscillator.mdl | 3ff97e29f12cfd524445c8a0ebd469b5e024befe |
| M06 | samples/pendulum/Single_Pendulum.mdl | 21dc4c36ef10836347eb2fdec86c46dc720850d7 |
| M07 | samples/Roessler_Chaos/roessler_chaos.mdl | ac8f76c3af1922cdc470b08f4ac1fb0e10121a69 |

Inspeccionadas ecuaciones y controles de los siete; además, registros del sketch de M01–M04. La incidencia anotada se deriva de balances y se cotejó manualmente con esos registros; no se ha implementado/validado un parser de sketches. Todos pertenecen al mismo repositorio y ya se conocían de MF-02; no constituyen una partición por autor ni un conjunto independiente. Son modelos publicados, no observaciones empíricas. M01–M04 son el piloto central; M05–M07 son controles de generalización/interpretación todavía sin anotación exhaustiva.

## 4. Correspondencias propuestas (no gold)

Roles conservan nombres del modelo. Para P01, S/u/v son stock/entrada/salida; para P03 se añade T. Para los patrones con acción neta, una expresión virtual se distingue explícitamente de un nodo.

| Modelo | Patrón | Roles | Resultado manual provisional |
|---|---|---|---|
| M01 | P04 | x=Teacup Temperature; g=Room Temperature; T=Characteristic Time; a=-Heat Loss to Room | relación algebraica por inversión de signo; a y gap son expresiones virtuales, no nodos explícitos |
| M01 | P05 | S=Teacup Temperature; g=Room Temperature; T=Characteristic Time; a=-Heat Loss to Room | misma ley diferencial tras invertir orientación de acción, no mismo grafo ni inicialización: 180 frente a 70 |
| M02 | P01 | S=Infectious; u=Succumbing; v=Recovering | núcleo local compatible; extremos internos conservados |
| M02 | P03 | S=Infectious; u=Succumbing; v=Recovering; T=Duration | núcleo compatible; inicialización distinta: 5 frente a 7.5 calculado con u(0)=1.5 y T=5 |
| M02 | P02 | S=Infectious; v=Recovering; T=Duration | sólo ley de salida; entrada Succumbing impide una instancia completa |
| M03 | P01 | S=Predators; u=Predator Births; v=Predator Deaths | núcleo local compatible |
| M03 | P01 | S=Prey; u=Prey Births; v=Prey Deaths | núcleo local compatible |
| M03 | P03 | S=Predators; u=Predator Births; v=Predator Deaths; T=Predator Lifespan | balance compatible; inicialización 20 frente a 200; no demostrar interpretación de retardo puro |
| M03 | P02 | S=Predators; v=Predator Deaths; T=Predator Lifespan | sólo ley de salida, hay entrada |
| M04 | P01 | S=Rookies; u=Hiring; v=Maturation | núcleo local compatible; Maturation termina en Experts |
| M04 | P01 | S=Experts; u=Maturation; v=Departure | núcleo local compatible; Maturation viene de Rookies |
| M04 | P01 | S=Task Backlog; u=Task Arrival; v=Task Completion | núcleo local compatible; salida contiene MIN |
| M04 | P03 | S=Rookies; u=Hiring; v=Maturation; T=Maturation Time | núcleo compatible; inicialización 5 frente a 37.5 (tabla a presión cero: Hiring=2.5; T=15) |
| M04 | P03 | S=Experts; u=Maturation; v=Departure; T=Average Tenure | núcleo compatible; inicialización 50 frente a 35/3 (Maturation=5/15; T=35) |
| M04 | P02 | S=Rookies; v=Maturation; T=Maturation Time | sólo ley de salida, hay entrada |
| M04 | P02 | S=Experts; v=Departure; T=Average Tenure | sólo ley de salida, hay entrada |

Resumen: seis propuestas P01 (1 SIR + 2 Lotka + 3 Workforce); cuatro P03 con diferencias de inicialización; cuatro leyes P02 incrustadas; una P04 y una P05 con acción virtual. **No se adjudica coincidencia exacta completa ni exhaustividad a estas 16 filas.** No existe positivo completo P02 en esta selección inicial.

## 5. Controles y dificultades reales

- M01: fuente indica dominio de fase líquida y tiempo característico 10; preservar unidades y límites documentados. Una equivalencia de campo no acredita igualdad de orientación ni trayectoria desde la misma inicialización.
- M02: el parámetro Total Population=1000 no coincide con la suma inicial de stocks 1005. El balance conserva 1005, no sustituir el parámetro por la suma. Susceptible tiene salida dependiente también de Infectious; no anotarla como Decay de tiempo constante. Recovered carece de salida explícita. Ninguna de ambas cumple la versión estricta de P01.
- M03: la ley de salida de Prey depende de Predators. Los animales no se transfieren materialmente de Prey a Predators en el archivo; son dos stocks con entradas/salidas distintas y dependencias informacionales cruzadas.
- M04: Hiring llama una tabla; Pressure to Hire es una diferencia normalizada y adimensional, no una acción de tasa P04. No confundir con Close Gap. Task Completion usa MIN; conservar función y no simplificar por régimen supuesto. Unidades de Rookies/Experts y otras variables no están completas.
- M05: posición integra velocidad y velocidad integra aceleración; aceleración proporcional a posición no es drenaje proporcional de velocidad. Las dimensiones impiden tratar posición y velocidad como dos depósitos de la misma materia.
- M06: cadena de auxiliares de torque, gravedad e inercia con SIN y amortiguamiento declarado cero (no asumir siempre cero si se estudia la estructura paramétrica). No convertir los estados angulares en depósitos materiales.
- M07: tres integradores con tasas nombradas y unidades vacías; no deducir transferencias materiales de dependencias de las tasas. Los controles M05–M07 quedan sin decisión exhaustiva de ausencia/presencia de los cinco patrones; servirán para revisar el IR.

## 6. Próximo paso inmediato

Formalizar solamente P01 y P03 para M02/M04 en un IR inspeccionable, preservar la inicialización como predicado separado, y generar una referencia provisional de roles antes de implementar el primer matcher. Revisar P04/P05 con el diagrama original cuando sea posible. Buscar una fuente pública adicional que contenga Decay puro y un Smooth con inicialización igual a la fuente, en vez de fabricar positivos. No ampliar a 10 modelos sólo para alcanzar una cifra. El estado del arte, el entrenamiento y el diseño de una plataforma quedan fuera de esta entrega.
