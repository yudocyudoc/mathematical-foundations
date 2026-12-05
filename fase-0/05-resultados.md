# Fase 0 / 05 — Resultados AMR directo

2026-12-05. [Commit previo a ejecución](https://github.com/yudocyudoc/mathematical-foundations/commit/d9e51d407b3b72d20ef672986e64ff9e0c0fb46f). [Primer run](https://github.com/yudocyudoc/mathematical-foundations/actions/runs/47504398203): regresión completa, transferencia abortada antes de N01 por SHA de origen mal transcrito (38 caracteres). [Corrección exclusiva de procedencia](https://github.com/yudocyudoc/mathematical-foundations/commit/764c28c0474151ede3dedc77dc744bca46f369ab); no cambios al matcher ni a referencias. [Run final](https://github.com/yudocyudoc/mathematical-foundations/actions/runs/47504505503). PySD 3.14.3, SymPy 1.14.0. SHA-256 matcher 9be5c01595d436adccde731642d59f473fd4af547599af4bb4e524b3b5e7f8bb idéntico en ambos lotes y primer run. Se verificaron 28 blobs originales; artefacto con AMR/resultados/fuentes y licencias, metadata comprobada, no se descargaron ni rehasharon sus bytes en el chat.

## Resultados (referencias provisionales, no gold)

| Lote | Modelos publicados con salida | P01 TP / esperados | Drenaje local TP / esperados | FP P01 / drenaje |
|---|---:|---:|---:|---:|
| 04, v03 sin adaptaciones nuevas (recalculado excluyendo suite errores) | 7/16 | 5/17 | 1/12 | 0/0 |
| Regresión 05 | 16/16 | 17/17 | 12/12 | 0/0 |
| Transferencia 05 | 7/7 | 6/6 | 6/6 | 0/0 |

Se recuperan las 12 P01 y 8 drenajes no evaluados, además de 3 omisiones conocidas (Capital y dos StudentStaff). P01 y drenaje se puntúan únicamente por tuplas stock/entrada/salida; no identidad de T, unidades, cierre, signo de flujo, inicialización o equivalencia dinámica. 16 modelos publicados incluyen S01, con familia indexada sin referencia de roles puntuable (15 anotados escalares). La transferencia es de siete archivos distintos, no independencia por autor o genealogía; referencias hechas por mismo revisor, conocidas por diseñador. No interpretación de F1 generalizable. Drenaje es propiedad local; nunca se emite Material Delay completo.

## Fallo de control nativo (conservar)

N08 contiene cinco llamadas SMOOTH: cuatro SmoothStructure y una SmoothNStructure. Referencia previa exigía cinco SmoothStructure, lo que mezcla clases distintas; control falla (4/5 llamadas inventariadas). S01 contiene DELAY N (clase DelayNStructure en PySD) y no se inventaría ningún retardo. El código cubre sólo tres clases fijas; las dos N no se implementaron. No corregir resultados ni referencia retroactivamente. D12 inventaría 1 DelayFixedStructure, D16 2 DelayStructure, S03 5 DelayFixedStructure, N01 3 SmoothStructure y N08 4 SmoothStructure. Son ocurrencias sintácticas tipadas, no reconstrucción/verificación de estados ocultos.

S01: una familia de balance con índices compatibles; no expansión ni prueba algebraica por componente. D07: produce resultado vacío pese a plantilla incompleta (no validador de ejecutabilidad). S02: frontend aborta por marcador de ecuación en módulo; no afirmar invalidez intrínseca. S04: XML inválido, bloqueado tras recuperación PySD. S03 y N08 son controles técnicos, no denominador principal.

## Qué queda sin demostrar

El matcher no aborta ante funciones ajenas a la subestructura. Eso no prueba que las evalúe correctamente; no hay suite aislada de semántica IF/time/sqrt ni simulaciones. La salida verifica algebraicamente el coeficiente positivo nominal con denominadores condicionados, no todo el dominio paramétrico; igualdad estructural depende de semántica exacta de AST. No hay análisis dimensional, inicialización, verificación completa de incidencia material, ni mapeo multidimensional general. El predicado P01 exige exactamente una entrada y una salida nombradas; balances con varias entradas/salidas se registran pero no se clasifican P01. No prueba de rendimiento ni entrenamientos.

## Decisión propuesta para Gemini

No seguir reparando P01/drenaje para obtener 100% en los mismos ejemplos. Conservar congelado el baseline AMR directo y los fallos de control. Definir qué información diferencia mecanismo funcional de motivo local: dependencias transitivas de entrada, fronteras, dimensiones y condiciones de inicialización. Incorporar semántica DelayN/SmoothN por cobertura nativa y evaluar mecanismo completo con referencia explícita, no llamar a un tipo AST equivalencia dinámica. Antes de un lote más amplio decidir qué utilidad concreta se busca en IGC: inventario explicable de mecanismos y roles, no pretexto para encoders. Gemini revisa esta decisión sin un protocolo ciego burocrático. 
