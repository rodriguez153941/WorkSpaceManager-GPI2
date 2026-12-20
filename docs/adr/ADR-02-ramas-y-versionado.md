# ADR-02: Flujo de ramas y aceleración de versiones
- **Estado:** Aceptado
- **Contexto:** El pipeline original versionaba con `v${{ github.run_number }}` y acoplaba la configuración a `appsettings.json`.
- **Decisión:** Aplicar GitHub Flow (`main` protegida + ramas cortas + PR), Conventional Commits, SemVer 2.0.0, caché de dependencias en CI y externalización de configuración.
- **Consecuencias:** Releases reproducibles, notas de versión automáticas y menor tiempo de preparación de entregas.
