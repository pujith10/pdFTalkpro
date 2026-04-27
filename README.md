# pdfTalk Pro

pdfTalk Pro is an advanced, locally-run document assistant that allows users to ask grounded questions across various document types including PDFs, Word documents (DOCX), PowerPoint presentations (PPTX), and website URLs. It leverages Retrieval-Augmented Generation (RAG) to provide accurate, context-aware answers with inline citations.

## Key Features

-   **Multi-Format Support:** Process and query information from PDFs, Word files, PowerPoint slides, and direct URLs.
-   **Local AI Integration:** Built to run locally using Ollama (e.g., `llama3`, `tinyllama`) ensuring privacy and offline capabilities. It also supports OpenAI models if configured.
-   **Hybrid Search Retrieval:** Combines semantic search (FAISS vector indexing) and keyword search (BM25) for highly accurate document retrieval.
-   **Optical Character Recognition (OCR):** Integrates `easyocr` to extract text from images embedded within PDFs.
-   **Interactive Chat UI:** Built with Streamlit, providing an intuitive chat interface, document health scoring, and source citations for every answer.
-   **REST API Support:** Includes a FastAPI backend (`/query` endpoint) to programmatically query processed document indexes.
-   **Reporting & Sharing:** Export chat sessions and insights to PDF reports or share them publicly.

## Architecture & Technology Stack

-   **Frontend:** Streamlit (`app.py`, UI components)
-   **Backend API:** FastAPI (`api/server.py`)
-   **RAG Engine:** LangChain, FAISS, Sentence Transformers
-   **Document Processing:** PyMuPDF (PDFs), python-docx (Word), python-pptx (PowerPoint), BeautifulSoup4 (URLs), EasyOCR (Image text)
-   **LLM Providers:** Ollama (Local), OpenAI (Cloud)
-   **Deployment:** Docker, Docker Compose

## Getting Started

### Prerequisites
- Python 3.9+
- [Ollama](https://ollama.com/) (if running local models)
- Docker & Docker Compose (optional, for containerized deployment)

### Installation

1.  **Clone the repository and install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Setup:**
    Create a `.env` file based on `.env.example`. Key variables include:
    -   `OLLAMA_MODEL` (e.g., "llama3")
    -   `ENABLE_OCR` ("true" or "false")
    -   `OPENAI_API_KEY` (optional, for OpenAI models)

### Running the Application

**Run the Streamlit UI:**
```bash
streamlit run app.py
```

**Run the FastAPI Backend (Optional):**
```bash
uvicorn api.server:app --reload
```

**Run with Docker Compose:**
```bash
docker-compose up --build
```
This will start the Streamlit app, Ollama service, and Redis.

## Project Structure

-   `app.py`: Main Streamlit application entry point.
-   `api/`: FastAPI server implementation.
-   `core/`: Core RAG logic, document extraction, chunking, and embedding pipelines.
-   `ui/`: Streamlit UI components and styling.
-   `export/` & `sharing/`: Modules for generating reports and saving insights.
-   `docker-compose.yml`: Docker orchestration configuration.
