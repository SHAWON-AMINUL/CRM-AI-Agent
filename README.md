# CRM AI Agent

An AI-powered CRM Agent built using FastAPI, React, Hugging Face Models, SQLite, and RAG.

## Features

### AI Chat Assistant
- Natural language conversations
- Context-aware responses
- Conversation memory
- Human-friendly response formatting

### CRM Management
- Create Leads
- View Leads
- Update Leads
- Delete Leads
- Lead Status Management
- Lead Filtering & Search

### Smart Agent Capabilities
- Intent Detection
- Automatic Tool Selection
- Multi-Step Workflows
- Natural Language Commands

### Knowledge Base (RAG)
- Company knowledge retrieval
- Document-based question answering
- CRM + Knowledge Base integration

---

## Tech Stack

### Frontend
- React
- Vite

### Backend
- FastAPI
- Python

### AI
- Hugging Face Models

### Database
- SQLite

### Knowledge Base
- RAG (Retrieval-Augmented Generation)

---

## Project Architecture

```text
User
 ↓
React Chat UI
 ↓
FastAPI Backend
 ↓
AI Agent
 ├── CRM Tools
 │    ├── Create Lead
 │    ├── Get Lead
 │    ├── Update Lead
 │    └── Delete Lead
 │
 ├── Conversation Memory
 │
 ├── Knowledge Base (RAG)
 │
 └── SQLite Database
```


## Project Progress

### Completed

- [x] Chat UI
- [x] FastAPI Backend
- [x] Frontend ↔ Backend Integration
- [x] Hugging Face Model Integration
- [x] Conversation Memory
- [x] SQLite Database
- [x] CRM CRUD Operations
- [x] Smart Agent Tool Calling
- [x] Response Formatting
- [x] RAG Knowledge Base

### Upcoming

- [ ] Session-Based User Memory
- [ ] Authentication & Roles
- [ ] Analytics Dashboard
- [ ] Autonomous CRM Actions
- [ ] Production Deployment

---

## Installation

### Clone Repository

```bash
git clone https://github.com/f223242/CRM-AI-Agent.git
```

### Backend

```bash
cd backend
pip install -r requirements.txt
```

### Frontend

```bash
npm install
npm run dev
```

### Run Backend

```bash
uvicorn app:app --reload
```

---

## Author

**Zubair Yaqoob**

Computer Science Student | AI & Machine Learning Enthusiast

GitHub:
https://github.com/f223242
