# 🎓 Document Intelligence System - Complete Architecture Guide

> **For Hackathon Reviewers & Developers**  
> This document explains the entire system from scratch in a beginner-friendly way.

---

## 📊 What Does This System Do?

This is a **Multi-Agent AI System** that reads documents (PDFs, Word docs, text files) and automatically extracts:

| Output | Description | Example |
|--------|-------------|---------|
| **📝 Summary** | What the document is about | "This document discusses environmental pollution types and solutions" |
| **✅ Action Items** | Tasks that need to be done | "Monitor water quality monthly" |
| **⚠️ Risks & Issues** | Potential problems and open questions | "Budget allocation unclear" |

**Bonus Features:**
- 🖼️ **Image Analysis** - Extracts and analyzes images from PDFs and DOCX files using OpenAI Vision
- 💾 **Smart Caching** - Same file = instant results (no reprocessing needed)

---

## 🏗️ Tech Stack

| Component | Technology | What It Does |
|-----------|------------|--------------|
| **🎨 Frontend** | Streamlit | Beautiful web UI for users |
| **🔀 Orchestration** | LangGraph | Controls the agent workflow (who runs when) |
| **🧠 AI Brain** | OpenAI GPT-4o-mini | Understands and analyzes text |
| **👁️ Vision AI** | OpenAI Vision | Analyzes images in documents |
| **📄 PDF Processing** | PyMuPDF (fitz) | Extracts text + images from PDFs |
| **📝 Word Processing** | python-docx | Extracts text + images from DOCX |
| **🖼️ Image Handling** | Pillow (PIL) | Processes and resizes images |

---

## 📁 Project Structure

```
document_intelligence/
├── streamlit_app.py        # 🎨 Web interface (what user sees)
├── orchestrator.py         # 🎯 LangGraph workflow controller
├── document_processor.py   # 📄 File reading, text extraction & image analysis
├── requirements.txt        # 📦 Python dependencies
├── ARCHITECTURE.md         # 📚 This file (you're reading it!)
│
├── agents/                 # 🤖 AI Agents folder
│   ├── __init__.py         # Package initialization
│   ├── base_agent.py       # 🔧 OpenAI integration (parent class)
│   ├── summary_agent.py    # 📝 Agent 1: Summary extraction
│   ├── action_agent.py     # ✅ Agent 2: Task extraction
│   └── risk_agent.py       # ⚠️ Agent 3: Risk identification
│
├── file_cache.json         # 💾 Cache for extracted document text
├── image_cache.json        # 💾 Cache for analyzed images
└── analysis_cache.json     # 💾 Cache for full analysis results
```

---

## 🔄 Complete System Workflow

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              STEP 1: USER INPUT                                 │
│                              📱 Streamlit Web UI                                │
│                                                                                 │
│   ┌─────────────────┐                    ┌─────────────────┐                   │
│   │   📄 UPLOAD     │        OR          │   ✍️ PASTE      │                   │
│   │   PDF/DOCX/TXT  │                    │   TEXT          │                   │
│   └────────┬────────┘                    └────────┬────────┘                   │
│            │                                      │                             │
│            └──────────────┬───────────────────────┘                             │
│                           ▼                                                     │
│                  🔑 Calculate File Hash (SHA-256)                               │
│                           │                                                     │
│                           ▼                                                     │
│            ┌──────────────────────────────┐                                    │
│            │  Check analysis_cache.json   │                                    │
│            │  "Have we seen this before?" │                                    │
│            └──────────────┬───────────────┘                                    │
│                           │                                                     │
│              ┌────────────┴────────────┐                                       │
│              ▼                         ▼                                        │
│        ⚡ CACHE HIT               🔄 CACHE MISS                                 │
│     (Return instant)           (Process new file)                              │
│                                       │                                         │
└───────────────────────────────────────┼─────────────────────────────────────────┘
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          STEP 2: DOCUMENT PROCESSING                            │
│                          📄 document_processor.py                               │
│                                                                                 │
│   ┌─────────────────────────────────────────────────────────────────────────┐  │
│   │                                                                         │  │
│   │   📄 PDF Files               📝 DOCX Files          📃 TXT/VTT Files   │  │
│   │   ─────────────              ────────────           ───────────────    │  │
│   │   • PyMuPDF (fitz)          • python-docx          • Direct read       │  │
│   │   • Extract text            • Extract text         • UTF-8 decode      │  │
│   │   • Extract images          • Extract images       • Simple parse      │  │
│   │                                                                         │  │
│   │   🖼️ Images Found? ──────────────────────────────────────────────────► │  │
│   │           │                                                             │  │
│   │           ▼                                                             │  │
│   │   ┌─────────────────────────────────────────────┐                      │  │
│   │   │     🔑 Calculate Image Hash                 │                      │  │
│   │   │     Check image_cache.json                  │                      │  │
│   │   │                                             │                      │  │
│   │   │   Cache Hit? → Return cached analysis       │                      │  │
│   │   │   Cache Miss? → Send to OpenAI Vision API   │                      │  │
│   │   │                                             │                      │  │
│   │   │   👁️ OpenAI Vision analyzes:               │                      │  │
│   │   │      • Diagrams → Extract architecture      │                      │  │
│   │   │      • Charts → Describe data               │                      │  │
│   │   │      • Photos → Describe content            │                      │  │
│   │   │                                             │                      │  │
│   │   │   💾 Save to image_cache.json               │                      │  │
│   │   └─────────────────────────────────────────────┘                      │  │
│   │                                                                         │  │
│   │   📦 OUTPUT: Combined text + image analysis                            │  │
│   │   💾 Save to file_cache.json                                           │  │
│   │                                                                         │  │
│   └─────────────────────────────────────────────────────────────────────────┘  │
│                                                                                 │
└───────────────────────────────────────┬─────────────────────────────────────────┘
                                        ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          STEP 3: LANGGRAPH ORCHESTRATOR                         │
│                          🎯 orchestrator.py                                     │
│                                                                                 │
│   ┌─────────────────────────────────────────────────────────────────────────┐  │
│   │                         LANGGRAPH STATE MACHINE                         │  │
│   │                                                                         │  │
│   │   The "state" is like a shopping cart that gets filled as it moves:    │  │
│   │                                                                         │  │
│   │   state = {                                                             │  │
│   │       document_content: "full text...",                                 │  │
│   │       document_chunks: ["chunk1", "chunk2", ...],                       │  │
│   │       metadata: {filename, word_count, ...},                            │  │
│   │       summary: {},          # ← Filled by Summary Agent                 │  │
│   │       action_items: [],     # ← Filled by Action Agent                  │  │
│   │       risks: []             # ← Filled by Risk Agent                    │  │
│   │   }                                                                     │  │
│   │                                                                         │  │
│   └─────────────────────────────────────────────────────────────────────────┘  │
│                                                                                 │
│   EXECUTION FLOW:                                                               │
│   ═══════════════                                                               │
│                                                                                 │
│   START ─────────────────────────────────────────────────────────────► END     │
│     │                                                                    ▲      │
│     ▼                                                                    │      │
│   ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐     │      │
│   │  📝 SUMMARY     │    │  ✅ ACTION      │    │  ⚠️ RISK        │     │      │
│   │     AGENT       │───►│     AGENT       │───►│     AGENT       │─────┤      │
│   │                 │    │                 │    │                 │     │      │
│   │  "What is this  │    │  "What needs    │    │  "What could    │     │      │
│   │   doc about?"   │    │   to be done?"  │    │   go wrong?"    │     │      │
│   │                 │    │                 │    │                 │     │      │
│   │  ADDS:          │    │  ADDS:          │    │  ADDS:          │     │      │
│   │  • overview     │    │  • tasks        │    │  • risks        │     │      │
│   │  • decisions    │    │  • owners       │    │  • questions    │     │      │
│   │  • constraints  │    │  • deadlines    │    │  • assumptions  │     │      │
│   └─────────────────┘    └─────────────────┘    └────────┬────────┘     │      │
│                                                          │              │      │
│                                                          ▼              │      │
│                                              ┌─────────────────┐        │      │
│                                              │  🔀 MERGER      │────────┘      │
│                                              │                 │               │
│                                              │  Removes        │               │
│                                              │  duplicates     │               │
│                                              │  and validates  │               │
│                                              └─────────────────┘               │
│                                                                                 │
└───────────────────────────────────────────────────────────────────────────────┬─┘
                                                                                │
                                                                                ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          STEP 4: DISPLAY RESULTS                                │
│                          📊 streamlit_app.py                                    │
│                                                                                 │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │
│   │  📝 SUMMARY │  │  ✅ ACTIONS │  │  ⚠️ RISKS   │  │  📥 JSON    │           │
│   │     TAB     │  │     TAB     │  │     TAB     │  │   DOWNLOAD  │           │
│   │             │  │             │  │             │  │             │           │
│   │  Overview   │  │  Task list  │  │  Risk list  │  │  Raw data   │           │
│   │  Decisions  │  │  Owners     │  │  Severity   │  │  for export │           │
│   │  Constraints│  │  Deadlines  │  │  Impact     │  │             │           │
│   └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘           │
│                                                                                 │
│   💾 Save full result to analysis_cache.json (for next time)                   │
│                                                                                 │
└─────────────────────────────────────────────────────────────────────────────────┘
```

---

## 📖 Step-by-Step Detailed Explanation

### **STEP 1: User Uploads a Document**

**File:** `streamlit_app.py`  
**Tool:** Streamlit

```python
# User sees a file upload widget
uploaded_file = st.file_uploader(
    "Drop your file here or click to browse",
    type=['pdf', 'docx', 'txt', 'vtt']
)

# When user clicks "Analyze" button:
if process_btn:
    file_bytes = uploaded_file.getvalue()  # Get raw bytes
    filename = uploaded_file.name           # e.g., "report.pdf"
```

**What happens:**
1. User drags a file onto the upload area (or clicks to browse)
2. Streamlit reads the file into memory as raw bytes
3. We calculate a SHA-256 hash of the file for caching:

```python
from document_processor import calculate_file_hash

file_hash = calculate_file_hash(file_bytes)
# Example: "a1b2c3d4e5f6..."  (64 character unique fingerprint)
```

**Why hash?** Same file always = same hash. This lets us detect if we've already processed this exact file before.

---

### **STEP 2: Check Cache (Instant Results!)**

**File:** `streamlit_app.py`  
**Tool:** Python JSON file handling

```python
# Check if we've already analyzed this file
if file_hash in st.session_state.analysis_cache:
    # 🎉 Cache hit! Return instant results
    result = st.session_state.analysis_cache[file_hash]
    st.success("⚡ Cache Hit! Using previously analyzed results.")
else:
    # Cache miss - need to process the file
    result = orchestrator.process_bytes(file_bytes, filename)
    
    # Save to cache for next time
    st.session_state.analysis_cache[file_hash] = result
    save_analysis_cache(st.session_state.analysis_cache)
```

**The 3-Level Cache System:**

| Cache File | What it Stores | Saves Time On |
|------------|---------------|---------------|
| `file_cache.json` | Extracted text from documents | Re-reading files |
| `image_cache.json` | OpenAI Vision image analysis | Vision API calls ($) |
| `analysis_cache.json` | Full agent analysis results | All 3 agent API calls |

---

### **STEP 3: Document Processing**

**File:** `document_processor.py`  
**Tools:** PyMuPDF (fitz), python-docx, Pillow, OpenAI Vision

This is the most complex step. Let's break it down:

#### 3a. Route to Correct Handler

```python
def process_document(file_input, filename):
    ext = os.path.splitext(filename)[1].lower()  # ".pdf"
    
    if ext == '.pdf':
        return process_pdf(file_input)
    elif ext == '.docx':
        return process_docx(file_input)
    elif ext == '.txt':
        return process_text(file_input)
    elif ext == '.vtt':
        return process_vtt(file_input)
```

#### 3b. PDF Processing (with Image Analysis)

```python
def process_pdf(file_input):
    # Open PDF with PyMuPDF
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    
    full_text = []
    
    for page_num, page in enumerate(doc):
        # Extract text
        page_text = page.get_text()
        full_text.append(page_text)
        
        # Extract images from this page
        images = page.get_images()
        for img_info in images:
            # Get image bytes
            img_bytes = extract_image_bytes(doc, img_info)
            
            # Analyze with OpenAI Vision (with caching!)
            analysis = analyze_image_with_cache(img_bytes)
            full_text.append(f"\n[IMAGE ANALYSIS: {analysis}]\n")
    
    return "\n".join(full_text)
```

#### 3c. Image Analysis with OpenAI Vision

```python
def analyze_image_with_openai(image_bytes):
    # Convert to base64 for API
    base64_image = base64.b64encode(image_bytes).decode('utf-8')
    
    # Call OpenAI Vision API
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Analyze this image. If it's a diagram, extract its structure..."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
    )
    
    return response.choices[0].message.content
```

**Caching prevents repeated API calls:**

```python
def analyze_image_with_cache(image_bytes):
    # Calculate unique hash for this image
    image_hash = hashlib.sha256(image_bytes).hexdigest()
    
    # Check cache
    cache = load_image_cache()
    if image_hash in cache:
        print("⚡ Image cache hit!")
        return cache[image_hash]
    
    # Not in cache - call OpenAI Vision
    analysis = analyze_image_with_openai(image_bytes)
    
    # Save to cache
    cache[image_hash] = analysis
    save_image_cache(cache)
    
    return analysis
```

---

### **STEP 4: LangGraph Orchestration**

**File:** `orchestrator.py`  
**Tool:** LangGraph (state machine for AI workflows)

#### 4a. Building the Graph

```python
from langgraph.graph import StateGraph, END

def _build_graph(self):
    # Create a graph with our state schema
    workflow = StateGraph(DocumentState)
    
    # Add nodes (each agent is a processing step)
    workflow.add_node("summary_agent", self._run_summary_agent)
    workflow.add_node("action_agent", self._run_action_agent)
    workflow.add_node("risk_agent", self._run_risk_agent)
    workflow.add_node("merger", self._merge_outputs)
    
    # Define the execution order (edges)
    workflow.set_entry_point("summary_agent")       # Start here
    workflow.add_edge("summary_agent", "action_agent")  # Then here
    workflow.add_edge("action_agent", "risk_agent")     # Then here
    workflow.add_edge("risk_agent", "merger")           # Then here
    workflow.add_edge("merger", END)                    # Finish!
    
    return workflow.compile()
```

**Think of it like an assembly line:**
```
START → [Summary] → [Action] → [Risk] → [Merger] → DONE
         Worker 1    Worker 2   Worker 3  Quality Control
```

#### 4b. The State Object

The "state" is like a shopping cart that gets filled as it moves through the assembly line:

```python
class DocumentState(TypedDict):
    # INPUT (what we start with)
    document_content: str           # The full text
    document_chunks: List[str]      # Text split into chunks
    metadata: Dict[str, Any]        # File info (name, size, etc.)
    
    # OUTPUT (filled by agents)
    summary: Dict[str, Any]         # ← Filled by Summary Agent
    action_items: List[Dict]        # ← Filled by Action Agent
    risks_and_open_issues: List[Dict]  # ← Filled by Risk Agent
    
    # STATUS
    current_agent: str
    processing_complete: bool
    errors: List[str]
```

#### 4c. Running the Workflow

```python
def _process_document(self, content, metadata):
    # Create initial state
    initial_state = {
        "document_content": content,
        "document_chunks": chunk_document(content, 4000),
        "metadata": metadata,
        "summary": {},
        "action_items": [],
        "risks_and_open_issues": [],
        "processing_complete": False
    }
    
    # Run the graph - this executes all agents in order
    final_state = self.graph.invoke(initial_state)
    
    # Return the results
    return {
        "summary": final_state["summary"],
        "action_items": final_state["action_items"],
        "risks_and_open_issues": final_state["risks_and_open_issues"]
    }
```

---

### **STEP 5: AI Agents Process Document**

Each agent has the same pattern:
1. Get the document text from shared memory
2. Send it to OpenAI with a specialized prompt
3. Parse the JSON response
4. Add results to the state

#### 5a. Summary Agent

**File:** `agents/summary_agent.py`  
**Tool:** OpenAI GPT-4o-mini

```python
class SummaryAgent(BaseAgent):
    def __init__(self):
        super().__init__(agent_id="summary_agent", name="Summary Agent")
        
        self.system_prompt = """You are an expert document analyst.
        
Extract:
1. OVERVIEW: A concise 2-4 sentence summary
2. KEY DECISIONS: Important decisions made in the document
3. CONSTRAINTS: Limitations or requirements mentioned

OUTPUT FORMAT (JSON only):
{
    "overview": "Brief 2-4 sentence overview",
    "key_decisions": ["Decision 1", "Decision 2"],
    "constraints": ["Constraint 1", "Constraint 2"]
}

Return ONLY valid JSON, no other text."""
```

**Example OpenAI Response:**
```json
{
    "overview": "This document discusses environmental pollution including air, water, and noise pollution. It outlines causes, effects, and mitigation strategies.",
    "key_decisions": [
        "Implement stricter emission standards",
        "Build water treatment facilities in industrial zones"
    ],
    "constraints": [
        "Budget limitations for pollution control",
        "Regulatory compliance deadlines must be met"
    ]
}
```

#### 5b. Action Agent

**File:** `agents/action_agent.py`

```python
self.system_prompt = """Extract all action items from this document.

For each task identify:
- description: What needs to be done
- owner: Who should do it (null if not mentioned)
- deadline: When it's due (null if not mentioned)
- confidence: How sure you are (high/medium/low)

OUTPUT FORMAT:
[
    {"task_id": "A1", "description": "...", "owner": "...", "deadline": null, "confidence": "high"},
    {"task_id": "A2", "description": "...", ...}
]
"""
```

**Example Response:**
```json
[
    {
        "task_id": "A1",
        "description": "Plant trees around sound generating sources",
        "owner": "Environmental Agency",
        "deadline": null,
        "confidence": "high"
    },
    {
        "task_id": "A2",
        "description": "Conduct monthly water quality monitoring",
        "owner": "Water Board",
        "deadline": "Monthly",
        "confidence": "high"
    }
]
```

#### 5c. Risk Agent

**File:** `agents/risk_agent.py`

```python
self.system_prompt = """Identify risks, open questions, and assumptions.

For each issue:
- type: "risk", "open_question", or "assumption"
- description: Clear description
- severity: "low", "medium", or "high"
- impacted_area: What area this affects

OUTPUT FORMAT:
[
    {"issue_id": "R1", "type": "risk", "description": "...", "severity": "high", "impacted_area": "health"}
]
"""
```

---

### **STEP 6: Merger Cleans Up**

**File:** `orchestrator.py`

The Merger removes duplicates (sometimes the same thing appears as both an action and a risk):

```python
def _merge_outputs(self, state):
    # Get action descriptions
    action_descriptions = {
        item["description"].lower()[:50] 
        for item in state["action_items"]
    }
    
    # Filter out risks that are too similar to actions
    filtered_risks = []
    for risk in state["risks_and_open_issues"]:
        risk_desc = risk["description"].lower()[:50]
        
        # Check similarity (Jaccard score)
        is_duplicate = any(
            similarity_score(risk_desc, action) > 0.7
            for action in action_descriptions
        )
        
        if not is_duplicate:
            filtered_risks.append(risk)
    
    return {"risks_and_open_issues": filtered_risks}
```

---

### **STEP 7: Display Results**

**File:** `streamlit_app.py`

```python
# Display results in tabs
tab1, tab2, tab3, tab4 = st.tabs(["📝 Summary", "✅ Actions", "⚠️ Risks", "📥 JSON"])

with tab1:  # Summary Tab
    st.markdown("### Overview")
    st.info(result["summary"]["overview"])
    
    st.markdown("### 🎯 Key Decisions")
    for decision in result["summary"]["key_decisions"]:
        st.markdown(f"• {decision}")

with tab2:  # Actions Tab
    for action in result["action_items"]:
        with st.expander(f"{action['task_id']}: {action['description'][:50]}..."):
            st.markdown(f"👤 **Owner:** {action['owner'] or 'Not assigned'}")
            st.markdown(f"📅 **Deadline:** {action['deadline'] or 'Not specified'}")

with tab4:  # JSON Download
    st.download_button("📥 Download JSON", json.dumps(result, indent=2))
```

---

## 🧠 How the OpenAI API Calls Work

**File:** `agents/base_agent.py`

All agents inherit from `BaseAgent` which handles OpenAI communication:

```python
class BaseAgent(ABC):
    def __init__(self, agent_id, name):
        # Load API key from environment
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        
        # Create OpenAI client
        self.client = OpenAI(api_key=self.api_key)
    
    def call_openai(self, system_prompt, user_prompt, temperature=0.3):
        """Make API call to OpenAI."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature,  # Low = consistent/focused
            max_tokens=2000
        )
        
        return response.choices[0].message.content
```

---

## 💾 The Caching System Explained

### Why 3 Cache Files?

| Cache | Purpose | Saves |
|-------|---------|-------|
| `file_cache.json` | Stores extracted text | Re-reading PDFs, re-analyzing images |
| `image_cache.json` | Stores Vision API results | OpenAI Vision API costs |
| `analysis_cache.json` | Stores full agent results | All 3 agent API calls |

### Cache Structure

**file_cache.json:**
```json
{
    "a1b2c3d4...": {
        "result": "Extracted text content...",
        "filename": "report.pdf",
        "processed_at": "2026-02-07T13:30:00",
        "character_count": 12270
    }
}
```

**image_cache.json:**
```json
{
    "e5f6g7h8...": {
        "analysis": "This is an architecture diagram showing...",
        "analyzed_at": "2026-02-07T13:30:05"
    }
}
```

**analysis_cache.json:**
```json
{
    "a1b2c3d4...": {
        "summary": {"overview": "...", "key_decisions": [...]},
        "action_items": [...],
        "risks_and_open_issues": [...]
    }
}
```

---

## 📊 Performance Characteristics

| Metric | First Time | Cached |
|--------|------------|--------|
| **Processing Time** | 10-20 seconds | < 1 second |
| **API Calls** | 3-4 (agents + images) | 0 |
| **Cost per Document** | ~$0.01-0.05 | $0 |

---

## 🔒 Security Considerations

1. **API Key Security:** Stored in `.env` file (never committed to git)
2. **Temporary Files:** Deleted immediately after processing
3. **No Cloud Storage:** Documents processed locally, only text sent to OpenAI
4. **Cache Files:** Stored locally in project folder

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up API key in .env file
echo "OPENAI_API_KEY=your-key-here" > .env
echo "OPENAI_MODEL=gpt-4o-mini" >> .env

# 3. Run the app
streamlit run streamlit_app.py

# 4. Open in browser
# Local URL: http://localhost:8501
```

---

## 🎯 Key Design Decisions

### 1. Multi-Agent Architecture
Instead of one AI doing everything, we have **3 specialized agents**. Each focuses on one task = better results.

### 2. LangGraph for Orchestration
Using LangGraph (not plain Python) because:
- Clear visual workflow
- State management built-in
- Easy to add new agents later
- Industry-standard pattern

### 3. Triple-Layer Caching
Three separate caches because:
- File extraction is slow → cache it
- Vision API costs money → cache it
- Agent calls take time → cache it

### 4. OpenAI Vision for Images
Documents often contain important diagrams. Ignoring images = missing information.

---

## 📝 Example Full Run

**Input:** `Environmental-Pollution.pdf` (12,270 characters, 1,803 words)

**Console Output:**
```
[13:30:02] 🚀 Initializing LangGraph Orchestrator
[13:30:02] 📄 Document Processor initialized
[13:30:02] 📝 Summary Agent initialized
[13:30:02] ✅ Action Agent initialized
[13:30:02] ⚠️ Risk Agent initialized
[13:30:02] 🔀 LangGraph workflow compiled

[13:30:02] 📁 Processing: Environmental-Pollution.pdf
[13:30:02] 📝 File hash: a1b2c3d4...
[13:30:02] 🔄 Processing new file...
[13:30:02] ✓ Extracted: 12,270 chars

[13:30:02] 📝 SUMMARY AGENT - Starting
    🤖 Calling OpenAI (gpt-4o-mini)...
    ✓ Response: 1001 chars
[13:30:05] ✓ Overview: 385 chars
[13:30:05] ✓ Key Decisions: 3 found
[13:30:05] ✓ Constraints: 2 found

[13:30:05] ✅ ACTION AGENT - Starting
    🤖 Calling OpenAI...
[13:30:11] ✓ Action Items: 8 found

[13:30:11] ⚠️ RISK AGENT - Starting
    🤖 Calling OpenAI...
[13:30:16] ✓ Risks/Issues: 7 found

[13:30:16] 🔀 MERGER - Complete
[13:30:16] 🎉 WORKFLOW COMPLETE!
```

**Output:**
- 📝 Summary with overview, 3 decisions, 2 constraints
- ✅ 8 action items with owners and deadlines
- ⚠️ 7 risks with severity levels

**Total Time:** ~14 seconds (first run), <1 second (cached)

---

## 🤝 Team

Built for **AidenAI Hackathon 2026**

Powered by:
- Streamlit 🎨
- LangGraph 🔀
- OpenAI GPT-4o-mini 🧠
- OpenAI Vision 👁️
