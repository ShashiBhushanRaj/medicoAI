Haan yaar 😄 **ab exactly ek hi `README.md` file ka content** de raha hoon. Isko **poora copy karke GitHub → README.md → Edit** mein paste kar dena. Koi second Markdown file nahi hai.

````markdown
# 🩺 MedicoAI

## AI-Powered Medical Report & Medication Assistant

MedicoAI is an AI-powered healthcare assistant that combines medical report processing, Generative AI, Retrieval-Augmented Generation (RAG), medication management, automated reminders, and medication adherence tracking into a single application.

The system allows users to upload medical reports, extract structured medical information, manage prescribed medications, generate medication schedules, track doses, and ask questions about their medical documents through an AI assistant.

> ⚠️ **Disclaimer:** MedicoAI is an educational/software project and is not a replacement for professional medical advice, diagnosis, or treatment.

---

## 🚀 Features

### 📄 Medical Report Processing

MedicoAI processes uploaded medical reports and extracts structured information from unstructured medical text.

The system can extract:

- Patient Name
- Patient Age
- Patient Gender
- Report Type
- Report Date
- Findings
- Diagnoses
- Medications
- Laboratory Values
- Recommendations

---

### 💊 Medication Management

Medications extracted from medical reports are stored as structured information.

Each medication can contain:

- Medication Name
- Strength
- Dose
- Frequency
- Duration
- Route
- Instructions
- Start Date
- End Date

Example:

**Medical Report:**

Paracetamol 500 mg, 1 tablet, twice daily, 5 days

**Extracted Information:**

- Name: Paracetamol
- Strength: 500 mg
- Dose: 1 tablet
- Frequency: Twice daily
- Duration: 5 days
- Route: Oral

---

### ⏰ Medication Reminders

The application generates medication schedules based on the medication dosage, frequency, and duration.

```text
Medication
    ↓
Dose
    ↓
Frequency
    ↓
Duration
    ↓
Schedule Generation
    ↓
Dose Logs
    ↓
Medication Reminders
````

Users can:

* Generate medication schedules
* View today's reminders
* View pending doses
* Mark doses as taken
* Mark doses as skipped
* Record the actual time a dose was taken

---

### 📊 Medication Adherence

MedicoAI tracks whether scheduled medication doses are taken or skipped.

Dose statuses:

```text
pending
taken
skipped
```

Example:

```text
Total Doses: 20
Taken:       17
Skipped:      3

Adherence: 85%
```

---

## 🤖 AI Medical Assistant

MedicoAI provides an AI assistant that allows users to ask questions about their medical information.

Example questions:

* What medications were prescribed to me?
* What is the dosage of my medicine?
* How many times should I take this medicine?
* How long should I take this medication?
* What are the findings in my medical report?
* What laboratory values are mentioned?
* What recommendations are present in my report?

The assistant uses retrieved medical context to provide answers based on the available documents.

---

## 🔎 Retrieval-Augmented Generation (RAG)

The project uses Retrieval-Augmented Generation to retrieve relevant information from medical documents before generating an AI response.

```text
User Question
      ↓
Question Embedding
      ↓
Semantic Search
      ↓
Relevant Medical Documents
      ↓
Retrieved Context
      ↓
Gemini AI
      ↓
Generated Answer
```

This allows the AI assistant to retrieve relevant information from uploaded documents instead of relying only on the language model's general knowledge.

---

## 🧠 Semantic Search

MedicoAI uses Sentence Transformers to generate vector embeddings for medical document content.

Embedding model:

```text
sentence-transformers/all-MiniLM-L6-v2
```

Processing pipeline:

```text
Medical Report
      ↓
Text Extraction
      ↓
Text Chunking
      ↓
Vector Embeddings
      ↓
Vector Store
      ↓
Semantic Search
      ↓
Relevant Context
```

---

## 🧠 Generative AI

Google Gemini is used for AI-powered medical information extraction and question answering.

The extraction system converts unstructured medical text into structured information.

Example:

```text
Input:
Paracetamol 500 mg, 1 tablet, twice daily, 5 days

Output:
Name: Paracetamol
Strength: 500 mg
Dose: 1 tablet
Frequency: Twice daily
Duration: 5 days
```

The extraction process is designed to extract information explicitly present in the medical report.

---

## 🔐 Authentication

The backend uses JWT-based authentication.

Authentication functionality includes:

* User Registration
* User Login
* JWT Token Generation
* Protected API Requests
* Authentication Middleware
* Logout

Sensitive credentials are stored using environment variables.

---

## 🗄️ Database

MedicoAI uses PostgreSQL as the primary relational database.

SQLAlchemy is used for database interaction and ORM functionality.

The database stores information related to:

* Users
* Medical Reports
* Medications
* Prescriptions
* Dose Logs
* Medication Status
* Adherence Information

---

# 🏗️ System Architecture

```text
                         USER
                           │
                           ▼
                  ┌─────────────────┐
                  │  React Frontend │
                  └────────┬────────┘
                           │
                           │ REST API
                           ▼
                  ┌─────────────────┐
                  │ FastAPI Backend │
                  └────────┬────────┘
                           │
             ┌─────────────┼─────────────┐
             │             │             │
             ▼             ▼             ▼
       ┌──────────┐  ┌───────────┐  ┌──────────┐
       │ Reports  │  │Medication │  │   RAG    │
       │Processing│  │ Management│  │  System  │
       └────┬─────┘  └─────┬─────┘  └────┬─────┘
            │              │             │
            ▼              ▼             ▼
       ┌──────────┐  ┌──────────┐  ┌─────────────┐
       │ Gemini   │  │ Schedule │  │ Sentence    │
       │   AI     │  │Generator │  │ Transformers│
       └────┬─────┘  └────┬─────┘  └──────┬──────┘
            │              │               │
            │              ▼               ▼
            │        ┌──────────┐    ┌──────────┐
            │        │ Dose Logs│    │  Vector  │
            │        └────┬─────┘    │  Search  │
            │             │           └────┬─────┘
            │             ▼                │
            │        ┌──────────┐          │
            │        │ Reminders│          │
            │        └────┬─────┘          │
            │             │                │
            └─────────────┼────────────────┘
                          ▼
                   ┌──────────────┐
                   │  PostgreSQL  │
                   │   Database   │
                   └──────────────┘
```

---

# 🔄 Complete Workflow

```text
User Registration / Login
          ↓
Medical Report Upload
          ↓
Medical Text Extraction
          ↓
Gemini AI Processing
          ↓
Structured Medical Information
          ↓
Medication Extraction
          ↓
Store Data in PostgreSQL
          ↓
Generate Medication Schedule
          ↓
Create Dose Logs
          ↓
Medication Reminders
          ↓
Track Taken / Skipped Doses
          ↓
Calculate Medication Adherence
          ↓
Create Document Embeddings
          ↓
Semantic Search / RAG
          ↓
User Asks AI Question
          ↓
Retrieve Relevant Context
          ↓
Gemini AI
          ↓
Final AI Response
```

---

# 🛠️ Technology Stack

## Frontend

* React
* JavaScript
* Vite
* Axios
* HTML
* CSS

## Backend

* Python
* FastAPI
* Uvicorn
* Pydantic
* SQLAlchemy

## Database

* PostgreSQL

## AI / ML

* Google Gemini
* Generative AI
* Sentence Transformers
* NLP
* Text Embeddings
* Semantic Search
* Retrieval-Augmented Generation
* AI Agents

## Authentication

* JWT
* Password Hashing

## Document Processing

* PDF Processing
* Text Extraction
* Medical Information Extraction

---

# 📁 Project Structure

```text
medicoAI/
│
├── backend/
│   │
│   ├── app/
│   │   │
│   │   ├── api/
│   │   │   └── routes/
│   │   │       ├── agent.py
│   │   │       ├── medications.py
│   │   │       ├── rag.py
│   │   │       ├── reminders.py
│   │   │       └── reports.py
│   │   │
│   │   ├── core/
│   │   │   └── config.py
│   │   │
│   │   ├── database/
│   │   │   ├── database.py
│   │   │   └── models.py
│   │   │
│   │   ├── reports/
│   │   │   ├── schemas.py
│   │   │   └── service.py
│   │   │
│   │   ├── schemas/
│   │   │   ├── medication.py
│   │   │   └── reminder.py
│   │   │
│   │   ├── services/
│   │   │   ├── medication_service.py
│   │   │   ├── rag_service.py
│   │   │   └── reminder_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── data/
│   │   ├── reports/
│   │   └── vector_store/
│   │
│   ├── .env.example
│   ├── .gitignore
│   └── requirements.txt
│
├── frontend/
│   │
│   ├── public/
│   │
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── ...
│
├── .gitignore
└── README.md
```

---

# ⚙️ Installation

## 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/medicoAI.git
cd medicoAI
```

## 2. Backend Setup

```bash
cd backend
python -m venv venv
```

### Windows

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file inside the `backend` directory.

```env
DATABASE_URL=your_postgresql_database_url
JWT_SECRET_KEY=your_jwt_secret_key
GEMINI_API_KEY=your_gemini_api_key
HF_TOKEN=your_huggingface_token
```

Never commit the `.env` file to GitHub.

Use `.env.example` to document the required environment variables without exposing real credentials.

---

# 🗄️ PostgreSQL Setup

Create a PostgreSQL database and configure the connection:

```env
DATABASE_URL=postgresql://username:password@localhost:5432/medicoai
```

---

# ▶️ Running the Backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

---

# ⚛️ Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend:

```text
http://localhost:5173
```

---

# 🔌 API Endpoints

## Medical Reports

```http
POST /reports/upload
```

Uploads and processes a medical report.

## Medications

```http
POST /medications/
GET /medications/
GET /medications/{medication_id}
```

## Reminders

```http
POST /reminders/generate/{medication_id}
GET /reminders/today/{medication_id}
GET /reminders/pending
PATCH /reminders/{dose_id}/taken
PATCH /reminders/{dose_id}/skipped
GET /reminders/adherence/{medication_id}
```

## AI Agent

```http
POST /agent/chat
```

Example request:

```json
{
  "question": "What medications were prescribed to me?"
}
```

## RAG

```http
POST /rag/search
POST /rag/ask
```

---

# 🔐 Security

Never upload sensitive credentials to GitHub.

The following values must remain private:

```text
DATABASE_URL
JWT_SECRET_KEY
GEMINI_API_KEY
HF_TOKEN
```

Recommended `.gitignore`:

```text
.env
.env.*
!.env.example

venv/
.venv/
myvenv/

__pycache__/
*.pyc
*.pyo

node_modules/
dist/

data/reports/
data/vector_store/

*.log
```

Real patient medical reports and personally identifiable medical information should never be uploaded to a public repository.

---

# 🎯 Skills Demonstrated

* Python
* FastAPI
* REST API Development
* PostgreSQL
* SQLAlchemy
* React
* JavaScript
* JWT Authentication
* Generative AI
* Google Gemini
* Prompt Engineering
* NLP
* Medical Information Extraction
* Sentence Transformers
* Text Embeddings
* Semantic Search
* Retrieval-Augmented Generation
* AI Agents
* Medication Scheduling
* Medication Reminders
* Dose Tracking
* Medication Adherence
* API Integration

---

# 🚧 Future Improvements

* Push medication notifications
* Email reminders
* Calendar integration
* Nearby pharmacy search
* Medicine availability
* Drug interaction detection
* Improved medical RAG
* Voice AI assistant
* Multi-language support
* Advanced adherence dashboard
* Medical analytics
* Automated testing
* Docker deployment
* Cloud deployment
* CI/CD pipeline
* Healthcare professional dashboard

---

# 👨‍💻 Author

## Shashi Bhushan Raj

AI/ML & Data Science Enthusiast

Interested in:

* Data Science
* Machine Learning
* Deep Learning
* Generative AI
* Retrieval-Augmented Generation
* Natural Language Processing
* Computer Vision
* AI Agents
* Healthcare AI

---

# ⚠️ Medical Disclaimer

MedicoAI is an educational and software-development project.

It should not be used as a replacement for a qualified healthcare professional.

The system should not be used to:

* Diagnose medical conditions
* Prescribe medication
* Change medication dosage
* Replace professional medical advice
* Make emergency medical decisions

Always consult a qualified healthcare professional for medical decisions.

---

# 📌 Project Status

**Active Development**

MedicoAI is currently under development, with ongoing improvements to the AI assistant, medical report extraction, RAG pipeline, medication management, reminders, adherence tracking, and frontend experience.

---

# ⭐ Support

If you find this project useful or interesting, consider giving the repository a ⭐ on GitHub.

