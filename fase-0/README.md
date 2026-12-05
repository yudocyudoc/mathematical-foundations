# Fase 0 — Reconocimiento estructural determinista

## Pregunta
¿Dónde falla realmente un procedimiento simbólico-topológico al identificar mecanismos conocidos y mapear roles en modelos formulados?

## Alcance inicial
Piloto diagnóstico: hasta 10 modelos públicos y 5 patrones documentados, seleccionados por procedencia, licencia, diversidad y posibilidad de inspección. No son todavía una evaluación independiente. Las cantidades son objetivos de trabajo, no cuotas que justifiquen casos artificiales o etiquetas inventadas. Primero recuperar las definiciones autorizadas de las moléculas de Hines; no reconstruirlas de memoria ni hacer pasar patrones provisionales por Hines.

## Entrada y salida
- IR tipado con stocks, flujos, auxiliares y parámetros, AST ordenado, incidencia material separada de dependencias informacionales; conservar unidades, dominios, restricciones, origen y enlaces implícitos. No suponer que el IR previo esté validado para todos los formatos.
- Catálogo de patrones con roles, interfaces, restricciones de incidencia, expresiones y supuestos.
- Salida por instancia: patrón, mapeo de roles, estado (exacto estructural / equivalente bajo reescritura verificada / aproximado con diferencias explícitas / indeterminado), evidencias y supuestos. Admitir solapamientos y automorfismos; no forzar top-1.
- No confundir ecuaciones netas equivalentes con mecanismos materiales equivalentes.

## Pasos mínimos
1. Inventario de fuentes, versiones, licencias y genealogía; elegir modelos que contengan patrones observables. Registrar errores de parser y exclusiones.
2. Formalizar patrones con referencias verificables y anotar instancias/roles independientemente del matcher. Si sólo hay un anotador, etiquetar como referencia provisional; registrar desacuerdos y mapeos alternativos.
3. Extraer IR, inspeccionar manualmente y contrastar con fuente. Conservar los auxiliares originales y la expansión trazable de auxiliares algebraicos sin estado; no expandir retardos/lookup/estado como si fueran constantes.
4. Baseline mínimo: tipos e incidencia, correspondencia de subgrafos con restricciones de roles, normalización simbólica bajo supuestos explícitos, comprobación de ecuaciones. Empezar con las herramientas sencillas; no adoptar e-graphs, GNN o un motor de feedback complejo sin una necesidad medida. Distinguir subgrafo inducido/no inducido según la definición del patrón.
5. Medir precisión, recall y F1 de instancias completas y de mapeos de roles (con equivalencias de simetría), cobertura, abstenciones y tiempo; publicar TP/FP/FN y examinar cada error. No convertir un fracaso del CAS en prueba de desigualdad. Separar latencia de parsing y matching.
6. Clasificar causas reales de fallo: IR, referencia ambigua, renombramiento, reescritura, composición, aproximación, coste. Sólo entonces decidir cómo extender el piloto y reservar familias/modelos independientes antes de validar mejoras.

## Límites y decisiones
No entrenar encoders en Fase 0. No fijar 90% F1 como umbral universal: los criterios de suficiencia y latencia se acordarán antes de una evaluación independiente en función del uso real; registrar resultados por tipo de error. El piloto no demuestra necesidad ni inutilidad general de una red neuronal. La inferencia desde datos (Escenario A) queda fuera del alcance activo.

Reutilizar MF-0001/MF-02 como insumos de ingeniería, no como evidencia de éxito de matching. Las discrepancias de simulación de MF-02B se mantienen pendientes de diagnóstico donde sean relevantes. No se requiere volver a simular todo para un primer matcher, pero no afirmar equivalencia dinámica no comprobada.

## Estado
Inspección inicial realizada: cinco patrones documentados de Hines v2.03 y siete modelos públicos revisados manualmente. Ver [01 — Inspección inicial](01-inspeccion-inicial.md). Las correspondencias son provisionales, no gold. Pendientes: revisión de diagramas originales, IR validado, referencia de roles independiente, matcher y resultados. Ningún experimento de matching nuevo ejecutado.


Actualización: [02 — Primer reconocedor determinista](02-primer-reconocedor.md). Piloto local P01/P03 en SIR/Workforce ejecutado; 7/7 correspondencias provisionales, sin positivos completos P03. Pendiente evaluación independiente y publicación del código reproducible.


Actualización: [03 — Diagnóstico en nueva fuente](03-diagnostico-nueva-fuente.md). V02 recuperó 1/4; tras reparación determinista v03, 4/4 y 7 correspondencias anteriores preservadas. Resultado de desarrollo, no evaluación independiente.


Actualización: [04 — Lote original, resultados](04-resultados.md). PySD 19/20 AMR, v03 finaliza 7/20; recuperación provisional P01 5/17 y drenaje 1/12. Sin nueva versión de matcher. Próxima decisión: análisis local directo del AMR.


Actualización: [05 — AMR directo](05-resultados.md). Regresión 16/16 modelos con salida, 17/17 P01 y 12/12 drenajes; transferencia 7/7, 6/6 de cada propiedad. Control SMOOTH falla por omisión SmoothNStructure. Sin prueba de mecanismos completos ni generalización independiente.
