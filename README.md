# 🌧️ Monsoon Mitra

### An AI-powered Rainfall Information Assistant using Retrieval-Augmented Generation (RAG)

Monsoon Mitra is an AI-powered assistant designed to help users understand rainfall-related safety information through natural language questions. It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from official rainfall and disaster-preparedness documents and generate context-grounded responses.

The project aims to make rainfall safety information more accessible, understandable, and easier to retrieve.

---

## 📌 Problem Statement

Rainfall-related information, safety guidelines, and preparedness instructions are often distributed across multiple official documents.

Finding relevant information from these documents can be time-consuming, particularly for users who need quick and understandable guidance.

Monsoon Mitra addresses this problem by providing a conversational interface where users can ask rainfall-related questions and receive answers grounded in relevant source documents.

## ✨ Key Features

- **Natural Language Question Answering:** Ask rainfall-related questions in everyday language.
- **Retrieval-Augmented Generation:** Retrieves relevant passages from official documents before generating responses.
- **Semantic Search:** Uses vector embeddings to identify relevant information based on meaning rather than exact keyword matching.
- **Source Attribution:** Returns source document information and page metadata where available.
- **Grounded Responses:** Instructs the LLM to answer using retrieved context instead of inventing information.
- **Insufficient Evidence Handling:** Designed to acknowledge when the available documents do not contain enough information.
- **Interactive Web Interface:** React-based interface for submitting questions and viewing answers.
- **REST API:** FastAPI backend for handling frontend requests and RAG processing.

## 🏗️ System Architecture

Monsoon Mitra follows a Retrieval-Augmented Generation architecture.

### 1. Document Ingestion
Official rainfall safety and disaster-preparedness documents are loaded and their text is extracted.

### 2. Text Chunking
Extracted documents are divided into smaller overlapping chunks to improve retrieval relevance.

### 3. Embedding Generation
The Qwen embedding model converts text chunks into numerical vector representations.

### 4. Vector Storage
ChromaDB stores the embeddings along with document metadata.

### 5. Retrieval
When a user asks a question, the system retrieves semantically relevant document chunks.

### 6. Response Generation
The retrieved context and user question are passed to the Qwen language model through a carefully designed prompt.

### 7. Response Delivery
FastAPI returns the generated answer and available source information to the React frontend.

### Architecture Flow

```text
           User
             |
             v
      React + Vite
        Frontend
             |
             v
       FastAPI Backend
             |
             v
       RAG Pipeline
             |
       User Question
             |
             v
      Embedding Model
             |
             v
       ChromaDB
      Vector Search
             |
             v
    Retrieved Context
             |
             v
     Qwen LLM (Ollama)
             |
             v
    Grounded Response
             |
             v
      Answer + Sources
             |
             v
       React Frontend
```

### Document Processing Pipeline

```text
Official PDF / TXT Documents
             |
             v
      Document Loading
             |
             v
       Text Extraction
             |
             v
       Targeted OCR
             |
             v
       Text Chunking
             |
             v
     Embedding Generation
             |
             v
        ChromaDB
```

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Frontend | React.js |
| Frontend Build Tool | Vite |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Embedding Model | qwen3-embedding:0.6b |
| Language Model | qwen3.5:4b |
| Local Model Runtime | Ollama |
| Document Processing | PyMuPDF, PyPDFLoader |
| OCR | Tesseract OCR |
| Version Control | Git and GitHub |

## 📂 Project Structure

```text
monsoon-mitra/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   │
│   ├── src/
│   │   ├── embedding/
│   │   └── rag/
│   │
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── App.jsx
│   │   └── ...
│   ├── package.json
│   └── package-lock.json
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── chroma_db/
│
├── .gitignore
└── README.md
```

*Note: Update this structure to match the final repository.*

## ⚙️ Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.10 or later (use a version compatible with your pinned dependencies).
- Node.js and npm.
- Ollama.
- Git.
- Tesseract OCR (required for OCR-based document extraction).

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd monsoon-mitra
```

### 2. Set Up the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Set Up Ollama Models

Install Ollama from:

https://ollama.com/

Download the embedding model:

```bash
ollama pull qwen3-embedding:0.6b
```

Download the generation model:

```bash
ollama pull qwen3.5:4b
```

Ensure Ollama is running before starting the backend.

### 4. Start the Backend

From the backend directory:

```bash
uvicorn main:app --reload
```

The API should be available at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Set Up the Frontend

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install frontend dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

Open the local URL displayed by Vite, typically:

```text
http://localhost:5173
```

## 🧪 Example Questions

Users can ask questions such as:

**Question 1:**

"What precautions should pedestrians take around flooded streets?"

**Question 2:**

"What should someone do before travelling during heavy rainfall?"

**Question 3:**

"Will my village receive 150 mm rainfall tomorrow?"

The third question helps demonstrate how the system handles questions for which its available documents may not provide sufficient evidence.

## 📸 Application Screenshots

Add actual application screenshots here after finalizing the frontend.

```text
screenshots/
    home-page.png
    question-answer.png
    source-attribution.png
```

Example Markdown:

```markdown
![Monsoon Mitra Home Page](screenshots/home-page.png)
```

## ⚠️ Limitations

Monsoon Mitra is an educational and experimental prototype.

- Responses depend on the quality and coverage of the available documents.
- The system does not independently verify the accuracy of retrieved documents.
- A language model may still generate incorrect information despite grounding instructions.
- The prototype should not be treated as an official weather forecasting or emergency alert service.
- It does not replace official IMD forecasts, government advisories, or emergency instructions.
- Local model inference requires sufficient system memory and computational resources.
- OCR extraction can introduce errors when processing scanned or complex documents.

**Important:** Always consult official sources such as the India Meteorological Department (IMD) and relevant government authorities for current forecasts, warnings, and emergency information.

## 🚀 Future Improvements

Potential improvements include:

- Integration with live weather and rainfall data APIs.
- District-level rainfall information.
- Multilingual question answering.
- Improved document retrieval and reranking.
- Better hallucination detection and response evaluation.
- Conversation history and contextual follow-up questions.
- Deployment for public access.
- Mobile-friendly interface.

## 🎯 Project Objective

The objective of Monsoon Mitra is to explore how modern AI Engineering technologies can be combined to build a practical, domain-specific information assistant.

The project provides hands-on experience with:

- Retrieval-Augmented Generation (RAG).
- Embeddings and semantic search.
- Vector databases.
- Large Language Models.
- Prompt engineering and grounded generation.
- FastAPI backend development.
- React frontend development.
- Local LLM deployment using Ollama.

## 👨‍💻 Author

**Piyush Kirdak**

B.Tech Computer Science Engineering Student

Interested in AI Engineering, Generative AI, Large Language Models, and Agentic AI.

---

⭐ If you find this project interesting, consider giving the repository a star!

**Disclaimer:** Monsoon Mitra is an independent educational project and is not affiliated with or endorsed by IMD, NDMA, or any government organization.
