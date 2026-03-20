# Agentic Pitch Pipeline

<p align="center">
  <b>Real-Time MLB Pitch Analytics + Agentic AI Betting Intelligence</b><br>
  Multi-Agent System · RAG · MLOps · +EV Detection
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue" />
  <img src="https://img.shields.io/badge/FastAPI-Production-green" />
  <img src="https://img.shields.io/badge/PyTorch-DeepLearning-red" />
  <img src="https://img.shields.io/badge/Docker-Containerized-blue" />
  <img src="https://img.shields.io/badge/MLflow-MLOps-orange" />
  <img src="https://img.shields.io/badge/LangGraph-AgentOrchestration-purple" />
</p>

---

## Overview

**Agentic Pitch Pipeline** is an end-to-end AI system that analyzes MLB pitch data in real time and identifies **+EV (Expected Value)** betting opportunities.

It combines:
- 📊 Structured Statcast data  
- 🧠 Retrieval-Augmented Generation (RAG) from scouting reports  
- 🤖 Predictive deep learning models  
- 🔄 Multi-agent orchestration  

> The result: a system that thinks like a data scientist, analyst, and betting strategist — simultaneously.

---

## System Architecture

Built with a **Local-First, Cloud-Ready** philosophy using Docker.

### Data Layer
- **Structured:** PostgreSQL / SQLite (Statcast via `pybaseball`)
- **Unstructured:** Pinecone vector DB (scouting reports for RAG)

### Intelligence Layer
- **Model:** PyTorch neural network  
  - Inputs: velocity, spin rate, pitch type, game context  
- **Tracking:** MLflow (experiments, metrics, versioning)

### Orchestration Layer
- **LangGraph Multi-Agent System**
  - SQL Data Agent  
  - RAG Analyst  
  - Betting Strategist  

### API Layer
- **FastAPI**
  - RESTful endpoint: `/analyze`
  - Real-time inference + decision pipeline

---

## How It Works

```text
           Statcast Data + Scouting Reports
                          │
                          ▼
                ┌───────────────────┐
                │   Data Ingestion  │
                └───────────────────┘
                          │
                          ▼
                ┌───────────────────┐
                │  Feature Engine   │
                └───────────────────┘
                          │
                          ▼
                ┌───────────────────┐
                │ PyTorch Model     │
                │ (Probability)     │
                └───────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────┐
        │ LangGraph Agent Orchestration   │
        │ SQL + RAG + Strategy Fusion    │
        └─────────────────────────────────┘
                          │
                          ▼
                ┌───────────────────┐
                │ +EV Detection     │
                └───────────────────┘
                          │
                          ▼
                     API Response
```

---

## Tech Stack

| Category | Technology |
| :--- | :--- |
| **Languages** | Python, SQL |
| **Frameworks** | FastAPI, LangChain, LangGraph |
| **AI/ML** | PyTorch, OpenAI API |
| **Databases** | PostgreSQL, SQLite, Pinecone |
| **MLOps** | MLflow |
| **DevOps** | Docker, Docker Compose |
| **Data Source** | Statcast (`pybaseball`) |

---

## Installation & Setup

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/agentic-pitch-pipeline.git
cd agentic-pitch-pipeline
```

### 2. Environment Variables
Create a `.env` file:
```env
OPENAI_API_KEY=your_key_here
PINECONE_API_KEY=your_key_here
```

### 3. Run with Docker
```bash
docker-compose up --build
```

### 4. Test the API
Open:
```
http://localhost:8000/docs
```

---

## Scaling to Production
While the current MVP runs locally for rapid prototyping, the architecture is designed to scale into a fully automated production environment:

### 1. Workflow Orchestration (Scheduled ETL)
* **Tool:** Apache Airflow
* **Implementation:** Deploying `seed_data.py` as a scheduled DAG to ingest Statcast data nightly, ensuring the model always reasons against the most recent player performance metrics.

### 2. Live Odds Integration
* **Tool:** The Odds API
* **Implementation:** A dedicated LangChain Tool within the orchestration layer to pull real-time sportsbook lines (DraftKings/FanDuel) for live +EV comparison.

### 3. Automated +EV Detection
```text
Intrinsic Probability (PyTorch Model) 
            vs. 
Market Implied Probability (Live API Odds)

Logic: IF Intrinsic % > Implied % + Margin → Trigger Webhook Alert
```

---

## Project Structure

```bash
.
├── api.py                      # FastAPI server
├── langgraph_orchestrator.py  # Multi-agent orchestration logic
├── train_model.py             # Model training + MLflow logging
├── seed_data.py               # ETL pipeline (Statcast ingestion)
├── setup_vector_db.py         # Pinecone + RAG setup
```

---

## 🔮 Future Improvements

- Live streaming data pipeline (Kafka)
- Feature store (Feast)
- Model deployment on AWS/GCP
- Frontend dashboard (Streamlit / React)
- Automated betting execution layer

---

## Contributing

Pull requests are welcome. For major changes, open an issue first to discuss ideas.

---

## Connect

If you found this interesting or want to collaborate, feel free to reach out or connect on LinkedIn.

---