# Fase 0 / 03 — Primera prueba en otra fuente

2026-12-05. Diagnóstico local; no evaluación ciega. Dos modelos didácticos publicados de Jim Duggan, repositorio [SDMR](https://github.com/JimDuggan/SDMR/tree/89bbfe65c25db5bcca511c10ef6527c8ebe35696), MIT. Selección dirigida tras inspeccionar cinco archivos. Referencia manual fijada antes de ejecutar v02, por el mismo revisor que conoce el código.

| Modelo | Ruta relativa al repositorio SDMR | Blob reportado |
|---|---|---|
| Delay | archive 2015/10 Lecture/Vensim/Delay.mdl | 4110d5175cc5d13f47c1b56174a73070c5211b4d |
| Customers | models/01 Chapter/Vensim/Customers.mdl | 8bf8a1a3d4846b0dffae0dcad89d78d5605a2f58 |

Se usaron extractos normalizados, sin alterar leyes; sketches cotejados manualmente. No se recalcularon hashes de bytes originales. Patrones P01/P03 según definición operativa de 01.

## V02 sin cambios

SHA-256 del código: 78094ba7e4aa6a9619cbe680f26325823e0b4f8a604287fa703968fc48fedd2a. Una de cuatro tuplas recuperada. Delay aborta por STEP (dos correspondencias no evaluadas); Customers recupera P01 pero no P03, ya que el tiempo no es un parámetro explícito. Sin correspondencias inesperadas respecto a referencia provisional.

## V03, reparación retrospectiva

SHA-256 del código: e4c873978cff135523a0c68106b725b0ee17254fe0ef3988e3a50295b9b98f4c.

1. Preservar STEP como función simbólica, registrar dependencia implícita de tiempo y controles. Evaluar únicamente en el tiempo inicial estrictamente anterior/posterior al evento; en frontera exacta o sin reloj, abstenerse. [Semántica Vensim](https://vensim.com/documentation/20485.html).
2. Reconocer salida proporcional S*k cuando k es parámetro positivo con unidad literal inversa de la unidad del reloj. T=1/k es rol virtual, no nodo fuente. Igualdad simbólica verificada.

| Modelo | P01 | P03 núcleo | Inicial real | Inicial del patrón | T nominal |
|---|---|---|---|---|---|
| Delay | sí | sí | 400 | 400 | 4 |
| Customers | sí | sí | 10000 | 70000/3 | 100/3 años |

Cuatro de cuatro tuplas y estados previstos tras reparación; no generalización. Delay es positivo de balance, ley y condición inicial, no certificación física/dimensional completa (faltan unidades). Customers conserva entrada endógena, por tanto no se infiere retardo material puro. SIR/Workforce: siete roles previos, estados, inicializaciones y extremos preservados. Ocho controles de ingeniería pasan, incluidos seis nuevos y dos anteriores.

Python 3.13.5, SymPy 1.14.0, NetworkX 3.6.1. No simulación, entrenamiento, validación independiente ni Actions. El ZIP local MF_Fase0_03_evidencia.zip contiene código v02/v03, referencias, entradas, drivers, resultados y manifiesto verificado. Este commit registra resultados; el código permanece en el paquete local.

## Siguiente decisión
Congelar v03 antes de seleccionar/anotar otro modelo con auxiliares intermedias y balances con múltiples entradas/salidas. Mantener separados fallos de ingestión, correspondencia y verificación. No introducir tecnologías nuevas sin fallo demostrado. No afirmar cobertura general de Vensim, unidades ni equivalencia global.
