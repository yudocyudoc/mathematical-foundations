# Laboratorio matemático de Buffalo (Colab)
 
Experimentos mínimos independientes, inspirados en la especificación de implementación v1.2 (26 de diciembre de 2026). No sustituyen la Fase 0 de este repositorio ni implementan Buffalo. No necesitan SDSC, una API de IA, datos privados ni GPU.

## Cuadernos

| Cuaderno | Abrir en Colab | Pregunta |
|---|---|---|
| 01 Inferencia | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/01_inferencia.ipynb) | ¿Se acumula correctamente la evidencia? |
| 02 Decisión | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/02_decision.ipynb) | ¿Qué cambia al separar pérdida y arrepentimiento? |
| 03 Intervención | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/03_intervencion_secuencial.ipynb) | ¿Cuándo una etapa reversible supera al compromiso? |
| 04 Dinámica | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/04_dinamica_clientes.ipynb) | ¿Qué queda después de retirar una intervención? |
| 05 Información | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/05_valor_informacion.ipynb) | ¿Cuándo vale pagar una medición antes de ensayar? |
| 06 Cafetería mínima: ASDM y BPTK-Py | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/06_cafeteria_asdm_bptk.ipynb) | ¿Qué cambia al reforzar caja o barra y al cambiar de simulador? |
| 07 Cafetería mínima: validación con PySimlin | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/07_simlin_validacion.ipynb) | ¿Qué errores detecta el validador nativo y cuáles requieren hipótesis de dominio? |
| 08 Cafetería mínima: OpenModelica y SystemDynamics | [Colab](https://colab.research.google.com/github/yudocyudoc/mathematical-foundations/blob/experimentos/buffalo-math-colab/buffalo-colab/08_openmodelica_validacion.ipynb) | ¿Qué verifica un compilador de ecuaciones y qué mecanismos pueden reutilizarse? |

Abrir el 03 primero si interesa el cambio de estrategia. Seleccionar runtime Python CPU y ejecutar todas las celdas. Modificar parámetros en las celdas iniciales y repetir. Dependencias: NumPy, SciPy, Matplotlib. Los cuadernos se guardan sin salidas para que cada ejecución sea reproducible. Si esta rama se elimina tras fusionar, sustituir su nombre por main en los enlaces.

## Resultados de referencia (ejemplos fabricados, no banco de negocios)

- 01: posterior secuencial coincide con la conjunta; duplicar una línea base cambia la media de 1.778 a 0.800. La mezcla de propuestas recupera las masas objetivo dentro de 0.03.
- 02: un cambio puede ser admisible por daño esperado y aun tener una pérdida efectiva muy grande; el ejemplo oracular cambia de decisión al agregar una alternativa que G/D rechaza.
- 03: compromiso completo G=4564, D=4505, no admisible con L=2500; etapa de 12 días G=7662, D=922 y peor etapa=1620, admisible en el mundo sintético. La precisión de señal es fija por construcción, no demuestra potencia estadística a 12 días.
- 04: pérdida inicial de 1591 y arrastre de 6555 tras retirar. Sin respuesta de clientes, el arrastre es cero. No se verifica ninguna magnitud de retorno real.
- 05: triaje seguido de prueba condicional vale 60.925 netos, frente a 25.25 de probar directamente. Contraejemplo al invariante de Blackwell con compuerta posterior obligatoria: 70 cae a 42.5 sin costo de medición; no contradice el teorema clásico de conjunto fijo.

- 06: dos motores ejecutan los mismos niveles y flujos. Con parámetros de demostración, reforzar caja cambia los pedidos pendientes de 30.66 a 43.27, y las entregas de 88.62 a 88.63. Se incluye diagrama de niveles y flujos, grafo causal derivado de ASDM con signos anotados, comparación de cuatro escenarios, conservación, demanda cero y refinamiento de paso temporal. ASDM 0.7.2 y BPTK-Py 3.4.2 fueron ejecutados localmente; las aserciones pasaron. El cuaderno instala estas versiones en Colab. No es calibración de una cafetería real.

- 07: PySimlin 0.8.5 generó el diagrama nativo, rechazó 5 de 9 mutaciones (referencias, unidades y ciclo algebraico); las 4 restantes fueron detectadas por comprobaciones explícitas del ejemplo. Los dos controles válidos y la reimportación XMILE pasaron. Ejecutado con Python 3.13.5, pandas 2.2.3 y NumPy 2.4.6; no se ejecutó en un kernel real de Colab.

- 08: OpenModelica 1.28.0 rechazó cinco de once mutaciones, emitió una advertencia dimensional pero simuló ese caso, y no detectó cinco errores semánticos sin comprobaciones adicionales. Los bloques SystemDynamics 2.1.2 reproducen las ecuaciones directas; base 30.655 pedidos pendientes, reforzar caja 43.265, reforzar barra 2.000. Se ejecutaron todas las celdas científicas localmente con compilador y bibliotecas preinstalados; la instalación apt del cuaderno en Colab queda por verificar. La vista Graphviz muestra conexiones extraídas del compilador, no un CLD completo ni un render nativo OMEdit.

## Verificación y alcance

Se ejecutaron todas las celdas de código en orden, en un espacio de nombres nuevo por cuaderno, usando Python local, NumPy 2.3.5, SciPy 1.17.0 y Matplotlib 3.10.8 (backend Agg); todas las aserciones pasaron. No se ejecutó un kernel real de Google Colab. No se inspeccionaron semillas reservadas ni se ejecutó Buffalo. No se reproduce el contrato completo: faltan el modelo físico, calibración de instrumentos, SMC continuo, restricción de servicio y evaluación oficial de SDSC.

**Decisión de investigación:** no convertir estos ejemplos en una nueva arquitectura. Si un invariante falla, distinguir error de implementación de una propiedad que no se deduce de las premisas. El contraejemplo del 05 exige precisar si se permite ignorar una señal o comprometer una política ex ante; elegir esa política es una decisión del contrato, no un parche numérico.
