# MITRE ATT&CK OSINT API

A lightning-fast, locally hosted FastAPI service bridging cyber threat intelligence and AI.

This API serves live MITRE ATT&CK Enterprise data and features a **fully offline, AI-powered semantic search engine for OSINT researchers.** It allows chatbots, analysts, or scripts to input raw, unstructured descriptions of attack behaviors and securely receive exact MITRE Technique attributions using mathematical vector similarity.

## ⭐ Key Features

- **True Semantic Search:** Unlike simple keyword matching, the engine understands concepts. (e.g., query "demands payment for locked files" and explicitly receive `T1486 - Data Encrypted for Impact`).
- **100% Offline AI Model:** Leverages `fastembed` (`BAAI/bge-small-en-v1.5`), meaning sensitive OpSec queries never touch external vendors (like OpenAI or Google). Everything computes safely on local CPU.
- **Dynamic STIX Parsing:** Ingests the raw, continuously updated MITRE STIX JSON directly from their official GitHub.
- **RESTful Architecture:** Clear, Pydantic-typed endpoints built on FastAPI.

---

## 🛠️ Tech Stack
* **Framework:** [FastAPI](https://fastapi.tiangolo.com/) 
* **Server:** [Uvicorn](https://www.uvicorn.org/)
* **AI Engine:** [FastEmbed](https://qdrant.github.io/fastembed/) (Local Word Embeddings)
* **Math Layer:** NumPy

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python 3.10+ installed. To make setup significantly faster, we highly recommend using [uv](https://github.com/astral-sh/uv).

### 2. Installation
Clone this repository and move into the project directory:

```bash
cd mitre-api
```

Create a virtual environment and install the required dependencies:

```bash
# Using uv (Recommended, super fast)
uv venv
uv pip install -r requirements.txt

# Or using standard pip
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Pre-Fetching the AI Model (Optional)
The very first time the API starts, it will securely download a ~100MB linguistic model from HuggingFace to your machine. To ensure it doesn't timeout if your network is slow, run the built-in loader script once:

```bash
uv run python test_download.py
```

### 4. Running the Server
Run the Uvicorn ASGI server with hot-reloading:

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 📡 API Endpoints Reference

Once the server is running, navigate to `http://localhost:8000/docs` to view the fully interactive Swagger UI dashboard.

### **Core Data Interfaces**
- `GET /api/v1/groups` - Retrieve all known Threat Groups (e.g., APT28).
- `GET /api/v1/groups/{group_id}` - Retreive by specific ID.
- `GET /api/v1/techniques` - Retrieve all MITRE Techniques.
- `GET /api/v1/techniques/{technique_id}` - Retrieve by specific ID.
- `GET /api/v1/software` - Retrieve list of associated Malware/Tools.

### **🧠 AI Semantic Search Interface**
- `POST /api/v1/search/techniques`
    - Parses a natural language sentence seamlessly into localized N-dimensional mathematics and returns the closest associated MITRE Techniques.

**Example Request:**
```json
{
  "query": "encrypts data and demands ransom payment ransomware",
  "top_k": 3
}
```

**Example Response:**
```json
[
  {
    "technique": {
      "name": "Data Encrypted for Impact",
      "description": "Adversaries may encrypt data on target systems or on large numbers of systems in a network to interrupt availability to system and network resources...",
      "external_references": [{"external_id": "T1486"}]
    },
    "similarity_score": 0.75
  }
]
```

---

## 🕵️‍♂️ OSINT Chatbot Integration Use-Case

If building an OSINT Chatbot on Slack/Discord, simply proxy user text to the `POST /api/v1/search/techniques` loop.

1. **User inputs prompt to Chatbot:** _"We found malicious doc macros writing to startup scripts."_
2. **Chatbot queries this API.**
3. **API instantly responds with:** `T1059.005` (Visual Basic) & `T1037` (Boot or Logon Initialization Scripts).
4. **Chatbot informs analyst** without writing logs locally ensuring security.
