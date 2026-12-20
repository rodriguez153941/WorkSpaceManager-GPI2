# ADR-03: Reparto Contenedor (eim-alu-69179) vs. Proveedores SaaS
- **Estado:** Aceptado
- **Contexto:** El contenedor `eim-alu-69179` incluye `git`, `python3`, `java`, `curl` y `jq`, pero no `dotnet`, `node`, `npm`, `mvn` ni `docker`.
- **Decisión:** Delegar compilación, tests, SAST, secretos y SBOM en GitHub Actions y SonarCloud, ticketing en GitHub Issues, y ejecutar en el contenedor la gestión Git y los scripts Python de *code churn*, verificación de SBOM y métricas DORA.
- **Consecuencias:** Reproducibilidad en runners gestionados y trazabilidad verificable desde el laboratorio virtual.
