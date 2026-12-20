# ADR-04: Herramientas de CI, seguridad, calidad y SBOM
- **Estado:** Aceptado
- **Decisión:** GitHub Actions + `dorny/paths-filter` (detección de cambios), SonarCloud (SAST y Clean Code), Gitleaks (secretos), Anchore Syft (SBOM en estándar OWASP CycloneDX) y script propio en Python sobre `git log --numstat` (code churn).
