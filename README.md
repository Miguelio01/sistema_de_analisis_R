# 🚀 Rappi Operations Intelligence System (ROIS)

[![Stack Backend](https://img.shields.io/badge/Backend-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Stack Frontend](https://img.shields.io/badge/Frontend-Next.js%2016-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)
[![Architecture](https://img.shields.io/badge/Architecture-Hexagonal%20+%20DDD-orange?style=for-the-badge)](https://en.wikipedia.org/wiki/Hexagonal_architecture_(software))
[![AI Engine](https://img.shields.io/badge/AI%20Engine-RAG%20+%20ChromaDB-blueviolet?style=for-the-badge)](https://www.trychroma.com/)

**ROIS** es una plataforma avanzada de análisis operativo diseñada para transformar datos complejos de logística en insights accionables mediante Inteligencia Artificial Generativa y Recuperación Aumentada (RAG).

## Arquitectura de Software

El sistema está construido bajo los principios de **Clean Architecture** y **Domain-Driven Design (DDD)**, garantizando desacoplamiento total entre la lógica de negocio y los detalles de infraestructura.

```mermaid
graph TD
    UI[Frontend Next.js 16] --> API[FastAPI Infrastructure]
    API --> Application[Application Services]
    Application --> Domain[Domain Entities & Logic]
    Application --> Infra[Infrastructure Adapters]
    Infra --> DB[(SQLite / ChromaDB)]
    Infra --> Excel[Excel Data Source]
    Infra --> Obsidian[Obsidian Knowledge Vault]
```

### Componentes Clave
- **AIEngine:** Motor agnóstico de procesamiento de lenguaje natural que integra datos tabulares y conocimiento semántico.
- **RAG Pipeline:** Ingesta dinámica de archivos Markdown desde una bóveda de Obsidian hacia una base de datos vectorial (ChromaDB).
- **Insight Service:** Capa de aplicación dedicada a la generación de reportes ejecutivos y detección de anomalías.

## Tech Stack

### Backend (Python 3.10+)
- **FastAPI:** Framework de alto rendimiento para la API.
- **SQLAlchemy:** ORM para la gestión de sesiones y persistencia de usuarios.
- **Pandas/Openpyxl:** Procesamiento analítico de datos operativos.
- **ChromaDB:** Vector Store para búsquedas semánticas.
- **LangChain/LLM Integration:** Factoría de modelos agnóstica para soporte multi-provider.

### Frontend (TypeScript / React 19)
- **Next.js 16 (App Router):** Arquitectura de componentes de servidor y cliente de última generación.
- **Tailwind CSS 4:** Estilizado atómico y moderno.
- **Framer Motion:** Animaciones fluidas de interfaz.
- **Recharts:** Visualización interactiva de KPIs operativos.

## Instalación y Configuración

### Requisitos Previos
- Python 3.10 o superior
- Node.js 18 o superior (pnpm recomendado)

### Configuración del Backend
1. Navega a la carpeta backend:
   ```bash
   cd backend
   ```
2. Crea un entorno virtual e instala dependencias:
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Configura las variables de entorno (`.env`):
   ```env
   DATABASE_URL=sqlite:///./rappi_ops.db
   OPENAI_API_KEY=tu_api_key
   DATA_PATH=./data/operations_data.xlsx
   VAULT_PATH=./data/ingestion_vault
   ```
4. Inicia el servidor:
   ```bash
   python src/api/main.py
   ```

### Configuración del Frontend
1. Navega a la carpeta frontend:
   ```bash
   cd frontend
   ```
2. Instala las dependencias:
   ```bash
   npm install
   ```
3. Inicia el entorno de desarrollo:
   ```bash
   npm run dev
   ```

## Funcionalidades Principales

1. **Chat Operativo Inteligente:** Consulta directa sobre métricas de zonas, pedidos y eficiencia de repartidores.
2. **Reportes Ejecutivos:** Generación automática de resúmenes semanales resaltando puntos críticos.
3. **Análisis de Anomalías:** Detección predictiva de fallos en la operación logística basándose en tendencias históricas.
4. **Base de Conocimientos Dinámica:** Sincronización en tiempo real con archivos de Obsidian para mantener el contexto regional actualizado.

---

Desarrollado Prueba Analitica M.
