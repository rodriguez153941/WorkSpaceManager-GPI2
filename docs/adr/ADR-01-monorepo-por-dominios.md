# ADR-01: Estrategia de repositorio (Monorepo por dominios)
- **Estado:** Aceptado
- **Contexto:** WorkSpaceManager agrupa 5 microservicios .NET, 3 librerías compartidas (Common, Models, DTOs), 2 clientes frontend y scripts SQL/Keycloak junto con documentación duplicada y diapositivas.
- **Decisión:** Adoptar un monorepo estructurado por dominios (`Services/`, `Shared/`, `clients/`, `infra/`, `docs/`) con `CODEOWNERS` y pipelines filtrados por ruta (*path filters*).
- **Consecuencias:** Permite trabajo en paralelo y CI aislado por servicio sin el sobrecoste de mantener 10 repositorios y un feed NuGet privado.
