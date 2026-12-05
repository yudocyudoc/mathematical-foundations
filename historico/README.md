# Histórico previo al reinicio

Corte: 2026-12-05. Commit original: `266ab07dd7a5eb15a19b821625a99dadd65cbbd7`.

Los archivos que ya estaban en GitHub se han trasladado a `pre-reinicio/` sin modificar su contenido. Los workflows originales están archivados fuera de la ruta activa `.github/workflows/`, por lo que no se ejecutarán automáticamente desde la rama activa. Los enlaces a ejecuciones antiguas siguen apuntando a su historial; los artefactos de Actions tienen caducidad.

| Material | Ubicación / referencia |
|---|---|
| MF-02B | pre-reinicio/.github/workflows/mf02b.yml; run 47318490370 |
| POC-01 | pre-reinicio/experiments/mf-poc-01; run 47417833427 |
| POC-02–05 | pre-reinicio/experiments/mf-poc-02-05; run corregido 47474864639 |
| POC-06 | pre-reinicio/experiments/mf-poc-06; run 47475459533 |
| MF-0001, MF-02 local, POC-07–12 | Paquetes de evidencia locales, no publicados en este repositorio |
| Informe de continuidad y revisión de Gemini | Archivo local del reinicio |

No interpretar POC-01–12 como una validación del reconocimiento de moléculas en modelos formulados. MF-12 fue negativo frente a baselines matemáticos; MF-13 queda suspendido. La evidencia previa se conserva para auditoría y eventual investigación separada (Escenario A), no como código activo ni como requisito de la nueva arquitectura.

La copia local completa se distribuye al propietario por separado; no se publica el modelo privado MF-0001, datos ni checkpoints locales sin una decisión explícita.
