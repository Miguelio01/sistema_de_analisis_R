# 🧠 Bitácora de Decisiones Técnicas: Sistema de Análisis Rappi

Este documento detalla las justificaciones arquitectónicas y de diseño del sistema, sirviendo como guía para futuros escalamientos y mantenimiento.

## 1. El "Cerebro de Obsidian" (Estructura de Conocimiento RAG)

### La Decisión
Se optó por utilizar una **Bóveda de Obsidian (Markdown)** en lugar de una base de datos documental tradicional (como MongoDB) para el almacenamiento de contexto operativo regional.

### Justificación Técnica
- **Edición Descentralizada:** El personal de operaciones puede actualizar información de zonas, restricciones de tráfico o notas de campo sin necesidad de interfaces de administración complejas. Solo necesitan editar un archivo `.md`.
- **Estructura Semántica Natural:** Obsidian permite relaciones entre zonas (links) que pueden ser explotadas en futuras versiones para mejorar la búsqueda por grafos.
- **Portabilidad:** Los datos son legibles por humanos y máquinas sin dependencias de infraestructura pesada.

### Mecánica de Ingesta (Pipeline RAG)
1. **Detección Dinámica:** El `ObsidianRepository` escanea la carpeta `data/ingestion_vault/BD/`.
2. **Chunking Semántico:** Cada archivo `.md` representa una entidad geográfica o de proceso única.
3. **Embeddings Agnostic:** Se generan vectores utilizando el modelo definido en `LLMProviderFactory` (OpenAI/Local).
4. **Vector Store:** Los vectores se indexan en **ChromaDB**, permitiendo que el `AIEngine` recupere contexto específico ("¿Qué problemas hay en Palermo?") en milisegundos.

---

## 2. Arquitectura Hexagonal + DDD

### La Decisión
Implementación de **Domain-Driven Design (DDD)** con puertos y adaptadores.

### Justificación Técnica
- **Independencia del LLM:** Podemos cambiar de OpenAI a un modelo local (Llama-3 via Ollama) simplemente creando un nuevo adaptador en la infraestructura, sin tocar la lógica de negocio.
- **Testabilidad:** Al tener el `Domain` aislado, podemos ejecutar pruebas unitarias sobre los cálculos de métricas sin necesidad de levantar la API o el motor de IA.
- **Mantenibilidad:** La separación clara entre `Application` (Casos de uso como `InsightService`) e `Infrastructure` evita el "código espagueti" conforme el sistema crece.

---

## 3. Motor Híbrido: Datos Estructurados vs. No Estructurados

### La Decisión
El `AIEngine` integra simultáneamente un `ExcelRepository` y un `ObsidianRepository`.

### Justificación Técnica
- **Visión 360°:** Los datos operativos (Excel) dan el "qué" (números, KPIs), mientras que la bografía de Obsidian da el "por qué" (contexto regional, eventos externos).
- **Inyección de Contexto:** El motor realiza una búsqueda vectorial en Obsidian antes de procesar el prompt final, asegurando que el LLM no "alucine" sobre zonas que no conoce.

---

## 4. Frontend de Alta Fidelidad (Next.js 16 + React 19)

### La Decisión
Uso de las versiones más recientes de Next.js y React, incluyendo Tailwind CSS 4.

### Justificación Técnica
- **Performance de Cómputo:** Los React Server Components (RSC) reducen la carga de JavaScript en el cliente, permitiendo dashboards pesados que cargan instantáneamente.
- **Experiencia de Usuario (UX):** La integración de `framer-motion` y `recharts` proporciona una interfaz "viva" que facilita la interpretación de anomalías críticas mediante feedback visual inmediato.

---

*Documento actualizado al 23 de Abril, 2026.*
