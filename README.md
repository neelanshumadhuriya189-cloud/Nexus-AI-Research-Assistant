# Nexus – AI Research & Document Intelligence Assistant

Nexus is an AI-powered assistant for web research, PDF analysis, and question answering using Retrieval-Augmented Generation (RAG), AI agents, and conversational memory.

## Features

- Autonomous AI research using web search
- PDF analysis and summarization
- RAG-based question answering
- Structured data extraction
- Persistent conversational memory
- Multi-step research workflows using LangGraph

## Tech Stack

Python, LangChain, LangGraph, Ollama, ChromaDB, SQLite, Streamlit, FastAPI, Tavily.

## Installation

Clone the repository:

```bash
git clone https://github.com/neelanshumadhuriya189-cloud/Nexus-AI-Research-Assistant.git
cd Nexus-AI-Research-Assistant
```

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Ollama Setup

Install Ollama from:

https://ollama.com/download

Download the required language model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting Nexus.

## Environment Variables

Create a `.env` file in the project root directory and add your Tavily API key:

```env
TAVILY_API_KEY=your_api_key
```

Get your API key from:

https://tavily.com/

**Never upload your `.env` file or expose your API key publicly.**

## Run Nexus

Start the Streamlit application:

```bash
streamlit run app/ui/streamlit_app.py
```

Open the local URL displayed in your terminal.

## Requirements

- Python 3.10 or later
- Ollama
- Qwen 2.5 3B model
- Tavily API key for web research

**Note:** Nexus currently runs locally. Users must install Ollama and download the required model on their computers.

## Author

Neelanshu Madhuriya