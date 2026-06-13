#  Repository Assistant

AI-powered GitHub Repository Assistant that analyzes entire codebases using Hybrid RAG (FAISS + BM25) and answers repository-specific questions using Groq LLMs.

---

##  Live Demo

**Web App:**
[Live Demo](https://repo-assistant.streamlit.app/)

---

## 📸 Screenshots

### Repository Indexing

![Repository Indexing](Screenshorts/home.png)

### Chat Interface

![Chat Interface](Screenshorts/question1.png)

### Answer Generation

![Answer Generation](Screenshorts/question2.png)


---

## ✨ Features

* Clone any public GitHub repository
* Automatic codebase parsing
* Smart code chunking with overlap
* SentenceTransformer embeddings
* FAISS semantic search
* BM25 keyword search
* Hybrid retrieval pipeline
* Repository-aware question answering
* Groq LLM integration
* Streamlit web interface

---

## 🛠️ Tech Stack

* Python
* Streamlit
* Sentence Transformers
* FAISS
* BM25
* Groq API
* GitPython

---

## 🏗️ How It Works

```text
GitHub Repository
        ↓
Clone Repository
        ↓
Read Source Files
        ↓
Create Chunks
        ↓
Generate Embeddings
        ↓
Build FAISS Index
        ↓
Build BM25 Index
        ↓
Hybrid Retrieval
        ↓
Groq LLM
        ↓
Repository-Specific Answer
```

---

## 🔑 Getting a Free Groq API Key

This project uses Groq for answer generation.

Groq provides a generous free tier, making it perfect for testing and personal projects.

### Step 1

Visit:
[https://console.groq.com](https://console.groq.com)

### Step 2

Create a free account using:

* Google
* GitHub
* Email

### Step 3

Open:

```text
API Keys
```

from the dashboard.

### Step 4

Click:

```text
Create API Key
```

### Step 5

Copy the generated key.

Example:

```text
gsk_xxxxxxxxxxxxxxxxxxxxxxxxx
```

### Step 6

Paste the key into the application when prompted.

---

##  Running Locally

### Clone Repository

```bash
git clone https://github.com/Mudit-pip/Repo-Assistant.git

cd Repo-Assistant
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Application

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

---

##  Usage

1. Open the web application.
2. Paste a public GitHub repository URL.
3. Paste your Groq API key.
4. Configure indexing parameters (optional).
5. Click **Index Repository**.
6. Ask questions about the codebase.

Example questions:

```text
What is this project about?

Explain the authentication flow.

Where is database initialization implemented?

How does API communication work?

Describe the project architecture.
```

---

## 📂 Project Structure

```text
Repo-Assistant/
│
├── app.py
├── rag.py
├── requirements.txt
└── README.md
```

---

##  Author

Mudit

GitHub: https://github.com/Mudit-pip
