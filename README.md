# pdfTalk Pro

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://pujith10-pdftalkpro-app-3oboeu.streamlit.app/)

**Live Demo:** [https://pujith10-pdftalkpro-app-3oboeu.streamlit.app/](https://pujith10-pdftalkpro-app-3oboeu.streamlit.app/)

pdfTalk Pro is an advanced, locally-run document assistant that allows users to ask grounded questions across various document types including PDFs, Word documents (DOCX), PowerPoint presentations (PPTX), and website URLs. It leverages Retrieval-Augmented Generation (RAG) to provide accurate, context-aware answers with inline citations.

## How It Works (RAG Architecture)

pdfTalk Pro is built on a **Retrieval-Augmented Generation (RAG)** pipeline. This approach bridges the gap between static Large Language Models (LLMs) and your dynamic, private data.

1. **Document Ingestion & Parsing:** The application accepts files or URLs, extracting raw text and structure. It uses specialized libraries like `PyMuPDF` for PDFs and `BeautifulSoup` for web scraping.
2. **Optical Character Recognition (OCR):** If a PDF contains images or scanned text, the built-in `easyocr` integration reads and extracts the text from these images, ensuring no data is left behind.
3. **Chunking & Embedding:** The extracted text is split into manageable chunks using Recursive Character Text Splitting. These chunks are converted into dense vector embeddings (mathematical representations of text) using Sentence Transformers.
4. **Hybrid Retrieval System:** When you ask a question, the system uses an `EnsembleRetriever`. It combines **Semantic Search** (using FAISS vector indexes to find conceptual matches) and **Keyword Search** (using BM25 to find exact word matches) to retrieve the most relevant document chunks.
5. **Generative Answering:** The retrieved context, along with your question and chat history, is fed into a Large Language Model (either a local model via Ollama, or OpenAI). The LLM synthesizes a grounded answer, citing the exact page numbers and source files.

## Key Features

- **Multi-Format Support:** Process and query information from PDFs, Word files, PowerPoint slides, and direct URLs.
- **Local AI Integration:** Built to run locally using Ollama (e.g., `llama3`, `tinyllama`) ensuring absolute privacy and offline capabilities. It also supports OpenAI models for cloud deployments.
- **Hybrid Search Retrieval:** Combines semantic search (FAISS) and keyword search (BM25) for highly accurate document retrieval.
- **Interactive Chat UI:** Built with Streamlit, providing an intuitive chat interface, document health scoring, and explicit source citations for every generated answer.
- **REST API Support:** Includes a FastAPI backend (`/query` endpoint) to programmatically query processed document indexes from external applications.
- **Reporting & Sharing:** Export chat sessions and insights to PDF reports, or share them publicly.

## Complete Local Setup Guide

Follow these instructions to run pdfTalk Pro entirely on your own device, ensuring 100% data privacy.

### Prerequisites
- **Python 3.9+** installed on your machine.
- **Git** to clone the repository.
- **[Ollama](https://ollama.com/)** installed and running. This is required for running local LLMs.

### Step 1: Clone the Repository
```bash
git clone https://github.com/pujith10/pdFTalkpro.git
cd pdFTalkpro
```

### Step 2: Set Up Python Environment
Create and activate a virtual environment to keep dependencies isolated:
```bash
# Create a virtual environment named 'env'
python3 -m venv env

# Activate it (Mac/Linux)
source env/bin/activate

# Activate it (Windows)
env\Scripts\activate
```

### Step 3: Install Dependencies
Install all required Python packages, including LangChain, Streamlit, and FAISS:
```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables
Create a `.env` file in the root directory based on `.env.example`:
```bash
cp .env.example .env
```
Inside your `.env` file, you can customize the models and features:
```env
# Use a local model downloaded via Ollama
OLLAMA_MODEL="llama3"

# Enable or disable Optical Character Recognition
ENABLE_OCR="true"

# (Optional) Add your OpenAI API Key if you prefer cloud models
# OPENAI_API_KEY="sk-..."
```

### Step 5: Pull the Local LLM (Ollama)
Ensure Ollama is running in the background, then pull the model you specified in your `.env` file (e.g., `llama3`):
```bash
ollama pull llama3
```

### Step 6: Run the Application

You can run the Streamlit frontend and FastAPI backend separately.

**To run the Streamlit User Interface:**
```bash
streamlit run app.py
```
*The UI will automatically open in your browser at `http://localhost:8501`.*

**To run the FastAPI Backend (Optional):**
If you want to use the REST API endpoints programmatically:
```bash
uvicorn api.server:app --reload --port 8000
```
*Access the interactive API docs at `http://localhost:8000/docs`.*

### Step 7 (Alternative): Run with Docker Compose
If you prefer containerization and have Docker installed, you can spin up the app, Redis, and Ollama together:
```bash
docker-compose up --build
```

## Project Structure

- `app.py`: Main Streamlit application entry point and User Interface.
- `api/`: FastAPI server implementation.
- `core/`: The core brain of the app (RAG logic, document extraction, chunking, embedding, and retriever pipelines).
- `ui/`: Streamlit UI components and CSS styling.
- `export/` & `sharing/`: Modules for generating downloadable reports and saving insights.
- `docker-compose.yml`: Docker orchestration configuration for isolated deployment.
