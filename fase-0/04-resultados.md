# Fase 0 / 04 — Resultados del lote de archivos originales

Fecha 2026-12-05. [Protocolo y corpus fijados antes de ejecución](https://github.com/yudocyudoc/mathematical-foundations/tree/1d24d8f86c16ced06dd06724ea036b2263ab2bc3/fase-0/04-lote). [Run completo](https://github.com/yudocyudoc/mathematical-foundations/actions/runs/47503034923). [Run fallido inicial](https://github.com/yudocyudoc/mathematical-foundations/actions/runs/47502929884): error de infraestructura en validación XML; ver infra-notes.md. Sin cambios a corpus, referencias o v03. El archivo ejecutado conserva SHA-256 e4c873978cff135523a0c68106b725b0ee17254fe0ef3988e3a50295b9b98f4c. PySD 3.14.3. Se comprobaron los 20 Git blob SHA sobre bytes originales obtenidos de los commits fijados, y se guardaron AMR serializados y originales en el artefacto (licencias incluidas). El artefacto tiene caducidad; no se descargaron/recalcularon sus bytes desde este chat.

## Resultado principal

| Etapa | Total | Modelos publicados |
|---|---:|---:|
| Archivos | 20 | 17 |
| PySD: AMR producido | 19 | 16 |
| Proyección a interfaz v03 | 10 | 9 |
| v03 finaliza | 7 | 7 |

Un aborto de frontend (Hares/Lynxes: texto de marcador de ecuación en módulos), nueve bloqueos de proyección (lógica, lookup inline, retardos, subíndices, XML con prefijo no declarado), tres abortos v03 (Time, SQRT, plantilla incompleta A FUNCTION OF). Ningún archivo sustituido; no equivale a validación semántica de AMR. El frontend acepta por recuperación XML el control S04 que no pasa XML estricto. El problema de módulos no queda evaluado hasta resolver el frontend. La proyección vuelve a serializar al formato antiguo: no se ha logrado aún el desacoplamiento definitivo. No se introducen nuevas reglas de matching.

## Comparación con anotación previa

| Tarea | TP | FP | FN entre modelos que finalizaron | Esperados totales anotados | Recuperados / esperados totales |
|---|---:|---:|---:|---:|---:|
| P01 local | 5 | 0 | 0 | 17 | 5/17 |
| Drenaje proporcional local (salida v03 P03) | 1 | 0 | 3 | 12 | 1/12 |

Las últimas fracciones son recuperación de extremo a extremo respecto de la referencia provisional, no F1 ni conteo de moléculas completas. Los casos bloqueados son no evaluados. P01: 12 correspondencias no alcanzaron evaluación. Drenaje: 8 no alcanzaron evaluación, 3 omitidas entre modelos finalizados (Capital, dos universidades de StudentStaffModel). Capital tiene tasa fraccional; StudentStaff usa coeficiente literal. Un resultado P03 con inicial_match en Retailer/Supply Line verifica balance, ley S/T y estado inicial nominal; no certifica un Material Delay completo con entrada independiente, dimensiones y contexto. No se puntuó la identidad del rol T ni se realizó anotación independiente; sin validación global, latencia, simulaciones ni entrenamiento.

## Evidencia por archivo

| ID | Modelo | Frontend | Proyección | v03 | Motivo |
|---|---|---|---|---|---|
| D01 | Integration | ok | ok | abort | ValueError: Unsupported expression: Name(id='time', ctx=Load()) |
| D02 | Capital | ok | ok | ok | — |
| D03 | Fractional Decrease | ok | ok | ok | — |
| D04 | FractionalIncrease | ok | ok | ok | — |
| D05 | StudentStaffModel | ok | ok | ok | — |
| D06 | University Competition | ok | blocked | — | unsupported_ast LogicStructure |
| D07 | High Level | ok | ok | abort | ValueError: Unsupported expression: Call(func=Name(id='a_function_of', ctx=Load()), args=[], keywords=[]) |
| D08 | Adjustment | ok | ok | ok | — |
| D09 | S Shaped Growth | ok | ok | ok | — |
| D10 | Solow | ok | ok | abort | ValueError: Unsupported expression: Call(func=Name(id='sqrt', ctx=Load()), args=[Name(id='v5', ctx=Load())], keywords=[]) |
| D11 | Overshoot | ok | blocked | — | unsupported_ast InlineLookupsStructure |
| D12 | FixedDelay | ok | blocked | — | unsupported_ast DelayFixedStructure |
| D13 | Retailer | ok | ok | ok | — |
| D14 | Department Store | ok | blocked | — | unsupported_ast InlineLookupsStructure; unsupported_ast InlineLookupsStructure |
| D15 | WorldModel | ok | blocked | — | unsupported_ast LogicStructure |
| D16 | Energy | ok | blocked | — | unsupported_ast DelayStructure; unsupported_ast DelayStructure |
| S01 | Subscripted Population | ok | blocked | — | subscript_ranges |
| S02 | Hares and Lynxes modules | abort | — | — | ParseError: Rule 'expr_type' didn't match at '{Enter equation for ' (line 1, column 1). |
| S03 | XMILE delay test | ok | blocked | — | unsupported_ast DelayFixedStructure; unsupported_ast DelayFixedStructure; unsupported_ast DelayFixedStructure; unsupported_ast DelayFixedStructure; unsupported_ast DelayFixedStructure; nonnegative_stock_semantics |
| S04 | XMILE smooth test | ok | blocked_invalid_xml | — | unbound prefix: line 2, column 4 |

## Decisión propuesta para revisión Gemini

No crear v04 a base de soporte de nuevos operadores. Prioridad: consumir AMR directamente, preservar operadores no interpretados como nodos tipados/estado desconocido, extraer incidencia de balances localmente, verificar dependencias sólo en el subgrafo necesario y registrar abstención local en lugar de abortar modelo. No tratar lookup/delay/IF como algebra sin estado ni omitir efectos físicos. Medir cuántas de las 12 correspondencias P01 y 8 de drenaje no evaluadas se vuelven evaluables antes de extender predicados. Mantener catálogo P01 + propiedad de drenaje local; Material Delay completo exige supuestos de entrada, inicialización, dimensiones y semántica explícitos. No justificar encoders. Después, decidir si es necesario análisis dimensional general o ampliación de catálogo. Gemini revisa resultados y decisiones; no se impone otro flujo de trabajo ciego entre agentes. El lote es diagnóstico dirigido, no holdout después de usarlo para orientar cambios. 
