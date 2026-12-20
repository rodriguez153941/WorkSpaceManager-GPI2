# ADR-05: Instrumentación de métricas DORA y ticketing
- **Estado:** Aceptado
- **Decisión:** Usar GitHub Releases para Deployment Frequency, comparación de commits hasta release para Lead Time for Changes, y GitHub Issues etiquetados (`incident`, `production`, `hotfix`, `rollback`) para CFR y MTTR, consultados vía API REST con `scripts/dora_metrics.py` desde el contenedor.
