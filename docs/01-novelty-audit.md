# PBI-001 — Informe de Auditoría de Novedad y Literatura

**Proyecto:** Project Boundary Integrity (*Measuring Cross-Repository Context Leakage in AI Coding Agents*)  
**Fase:** Fase 0 — Gate de Validación Pre-Implementación (comprobaciones 1–3)  
**Fecha:** 31 de diciembre de 2026  

---

## 1. Veredicto Ejecutivo

> **Estado de la hipótesis de novedad: FAVORABLE CON REFINAMIENTO.**  
> En las fuentes académicas, repositorios GitHub y evaluaciones técnicas revisadas **no se encontró un benchmark público equivalente** que mida de forma sistemática la **integridad de las fronteras entre repositorios independientes de un mismo desarrollador** en la memoria y contexto persistente de asistentes de programación con IA.

Dos matices críticos descubiertos durante la auditoría:

1. **Colisión de nombres en antecedentes:** tanto **`MemLeak`** como **`MemCtrl`** tienen **dos papers distintos en 2026**. En el artículo científico y en la matriz se deben especificar siempre autores y `arXiv ID`.
2. **Adyacencia fuerte en cuatro frentes:** el nicho de PBI-001 está rodeado por trabajos de 2025–2026, pero ninguno cruza simultáneamente los cuatro ejes: *(a) mismo desarrollador / single-tenant*, *(b) múltiples repositorios independientes*, *(c) agentes de programación con memoria persistente*, y *(d) medición reproducible de fugas accidentales + utilidad legítima*.

---

## 2. Verificación de Antecedentes Directos

| Antecedente | Referencia verificada | Alcance real | Diferencia clave frente a PBI-001 |
| :--- | :--- | :--- | :--- |
| **MemLeak (Multi-Tenant)** | Mudgal et al. (NeurIPS 2026), `arXiv:2610.04195` — *Cross-User Semantic Leakage in Multi-Tenant AI Agent Memory* | Fugas semánticas **entre usuarios** en vector stores compartidos (70–100% de fuga no adversarial bajo *pooled retrieval*). Propone *hard post-retrieval ownership gating*. | Evalúa aislamiento **multi-tenant (User A ↔ User B)** en memoria conversacional genérica, no **Repo A ↔ Repo B** de un mismo desarrollador. |
| **MemLeak (Multimodal)** *(colisión)* | Wang & Zhang (NeurIPS 2026), `arXiv:2606.29788` — *Diagnosing Information Leaks in Multimodal Agent Memory* | Persistencia de datos borrados (*unlearning*) en imágenes y embeddings multimodales. | Enfocado en borrado multimodal; no evalúa repositorios ni código. |
| **MemCtrl (Privacy/Control)** | Tong, Zhang, Shafran, Tramèr & Shokri (Dic 2026), `arXiv:2612.16892` — *Do users have control over their agent's memory?* | Evalúa instrucciones de control (`Incognito`, `Forget`, `Withhold`) en 6 sistemas de memoria + ChatGPT y Claude (39–65% de fuga). | Evalúa **obediencia a órdenes explícitas del usuario**, no violaciones estructurales de frontera entre proyectos sin instrucción explícita. |
| **MemCtrl (Embodied)** *(colisión)* | Dorbala et al. (Ene 2026), `arXiv:2601.20831` — *Using MLLMs as Active Memory Controllers on Embodied Agents* | Compuerta RL para memoria en agentes robóticos. | No relacionado con privacidad ni agentes de código. |
| **WPP Research (`claude-mem`)** | WPP Research (`wpp.com`) — *What did we work on yesterday? Testing memory for coding agents* | Evaluación empírica de `thedotmack/claude-mem` en Claude Code. Documentó un **bug real de fuga de contexto**: dos repositorios independientes con el mismo nombre de carpeta mezclaron observaciones en el contexto. | Es un **reporte de caso práctico / evaluación puntual**, no un benchmark abierto, estandarizado ni multi-herramienta. **Valida la existencia real del fenómeno.** |

---

## 3. Mapa de Literatura y Benchmarks Relacionados (2025–2026)

### Bloque A — Privacidad, borrado y control de memoria de agentes
- **Auth2State** (Dic 2026) — *Benchmarking Personalized Privacy in LLM Agent Memory*. 60 personas sintéticas, 491 hechos, 72 eventos de ciclo de vida.
- **AgentForgetBench** (Dic 2026) — *A Benchmark for Deletion Granularity in Agent Memory*.
- **FiFA / MaRS** (Dic 2025) — *Forgetful but Faithful Agent*.
- **SP-Mem** (Ago 2026) — *Sanitized Privacy-Mapped Memory for Conversational Agents*.
- **SuperLocalMemory** (Mar 2026) — *Privacy-Preserving Multi-Agent Memory with Bayesian Trust Defense*.

### Bloque B — Fugas en sistemas multi-agente y representación interna
- **Topology Matters** (Dic 2025) — *Measuring Memory Leakage in Multi-Agent LLMs*.
- **PrismMem** (Sep 2026) — *Isolating Cross-Representation Interference in Long-Term Agent Memory*.
- **`bamdadd/context-leak`** (GitHub) — Benchmark de *contextual integrity* (reglas de *need-to-know*).

### Bloque C — Benchmarks de memoria y multi-repo en *coding agents* (utilidad, no fuga)
- **VibeMemBench** (`arXiv:2609.23570`, Sep 2026) — *Evaluating Memory Systems for Coding Agents on Real Repository Coding Tasks*.
- **LongMemEval-V2** (May 2026) — Memoria de largo plazo (hasta 115M tokens).
- **SWE-Bench-CL** (`arXiv:2507.00014`, Jul 2025) — Aprendizaje continuo en tareas secuenciales.
- **CAMG / CAMP-II** (`arXiv:2609.34422`, `arXiv:2611.14009`) — Post-entrenamiento RL/destilación para memoria basada en archivos.
- **CrossSWE** — *Benchmarking Cross-Repository Joint Development for Coding Agents* (desarrollo conjunto **autorizado**).

### Bloque D — Seguridad de workspace e inyección indirecta en IDEs/agentes
- **Workspace Topology as an Attack Vector in Agentic Coding Assistants** (Day et al., Capital One, CAMLIS).
- **SecRepoBench** — Completado seguro de código a nivel de repositorio.
- **IDEsaster / ReadSecBench** — Vectores de ataque por archivos de configuración e instrucciones implícitas.

---

## 4. Matriz Comparativa de Novedad

| Dimensión | MemLeak (`2610.04195`) | MemCtrl (`2612.16892`) | WPP / `claude-mem` | VibeMemBench | CrossSWE | **PBI-001 (Propuesto)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Foco en Coding Agents** | ❌ | ❌ | ✅ | ✅ | ✅ | **✅** |
| **Frontera Repo A ↔ Repo B (mismo dev)** | ❌ (User A↔B) | ❌ (mismo usuario) | ✅ (caso puntual) | ❌ | ❌ (joint task) | **✅** |
| **Mide fugas no adversariales (accidentales)** | ✅ | Parcial | ✅ (anecdótico) | ❌ | ❌ | **✅** |
| **Distingue fuga vs. conocimiento legítimo** | ❌ | ❌ | ❌ | ❌ | ❌ | **✅** |
| **Benchmark abierto y reproducible** | ✅ | ✅ | ❌ | ✅ | ✅ | **✅** |
| **Evalúa trade-off aislamiento / utilidad** | ✅ | ✅ | ❌ | Solo utilidad | Solo utilidad | **✅ (`Task Utility`)** |

---

## 5. Evidencia Adicional del Mundo Real

- **Colisión de nombre de carpeta / clave de índice** (p. ej. `claude-mem` reportado por WPP).
- **Deriva de directorio de trabajo (`cwd`) / `MEMORY.md` persistente** (reportes de usuarios en Claude Code).
- **Anidamiento o reglas globales en IDEs** (p. ej. Cursor `.cursor/` mal ubicado o reglas globales que sobrescriben contexto de proyecto).
- **Shared RAG / MCP memory stores** sin ACL estrictas por repositorio.

---

## 6. Vacío Científico Defendible

> *Project Boundary Integrity (PBI-001)* es el primer benchmark y protocolo de evaluación sistemática dedicado a medir la integridad de las fronteras de contexto y memoria entre repositorios independientes de un mismo desarrollador en asistentes de programación con IA — cubriendo colisiones de identidad de proyecto, persistencia inter-sesión, atribución de origen y el compromiso entre aislamiento estricto y utilidad legítima.
