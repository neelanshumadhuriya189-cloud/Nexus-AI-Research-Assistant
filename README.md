# Nexus – AI Research & Document Intelligence Assistant

Nexus is an AI-powered assistant that performs web research, analyzes PDF documents, and answers questions using RAG and conversational memory.

## Features
- Autonomous AI research
- PDF analysis and summarization
- RAG-based question answering
- Structured data extraction
- Persistent conversational memory

## Tech Stack
Python, LangChain, LangGraph, Ollama, ChromaDB, SQLite, Streamlit, FastAPI.

## Installation

```bash
git clone https://github.com/neelanshumadhuriya189-cloud/Nexus-AI-Research-Assistant.git
cd Nexus-AI-Research-Assistant
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Install Ollama and download the model:

```bash
ollama pull qwen2.5:3b
```

Create a `.env` file and add your Tavily API key:

```env
TAVILY_API_KEY=your_api_key
```

## Run

```bash
streamlit run app/ui/streamlit_app.py
```

**Note:** Each user must install Ollama and download the model to run Nexus locally.

## Author
Neelanshu Madhuriya
