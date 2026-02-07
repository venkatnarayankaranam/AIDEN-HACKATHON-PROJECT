# Multi-Agent Deep Document Intelligence System

A Streamlit + LangGraph + OpenAI powered multi-agent AI system for extracting structured intelligence from documents.

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run streamlit_app.py
```

Open **http://localhost:8501** in your browser.

## 📁 Project Structure

```
document_intelligence/
├── streamlit_app.py      # Streamlit UI
├── orchestrator.py       # LangGraph agent workflow
├── document_processor.py # Document loading & chunking
├── requirements.txt      # Dependencies
├── README.md
└── agents/
    ├── __init__.py
    ├── base_agent.py     # OpenAI integration
    ├── summary_agent.py  # Summary extraction
    ├── action_agent.py   # Task extraction
    └── risk_agent.py     # Risk identification
```

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Orchestration | LangGraph |
| AI | OpenAI GPT-4o-mini |
| PDF Processing | PyMuPDF |

## 🤖 Three AI Agents

| Agent | Purpose |
|-------|---------|
| 📝 Summary | Extracts overview, decisions, constraints |
| ✅ Actions | Identifies tasks with owners, deadlines, dependencies |
| ⚠️ Risks | Finds risks, open questions, assumptions |

## 📤 Output Format

```json
{
  "summary": {
    "overview": "string",
    "key_decisions": ["string"],
    "constraints": ["string"]
  },
  "action_items": [
    {
      "task_id": "A1",
      "description": "string",
      "owner": "string | null",
      "dependency": "string | null",
      "deadline": "string | null",
      "confidence": "high | medium | low"
    }
  ],
  "risks_and_open_issues": [
    {
      "issue_id": "R1",
      "type": "risk | open_question | assumption",
      "description": "string",
      "severity": "low | medium | high",
      "impacted_area": "string"
    }
  ]
}
```

## ⚙️ Configuration

Create a `.env` file in the parent directory:

```env
OPENAI_API_KEY=your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

---
Built for AidenAI Hackathon 2026 🚀
