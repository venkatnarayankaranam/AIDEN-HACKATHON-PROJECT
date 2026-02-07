"""
LangGraph-based Multi-Agent Orchestrator
Uses LangGraph for stateful, graph-based agent coordination.
With detailed terminal logging for visibility.
"""

import os
import re
from typing import Dict, Any, List, TypedDict
from langgraph.graph import StateGraph, END
from datetime import datetime

from agents import SummaryAgent, ActionAgent, RiskAgent
from document_processor import (
    process_document,
    process_document_with_cache,
    calculate_file_hash
)


def log(message: str, level: str = "INFO"):
    """Print colored log messages to terminal."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    colors = {
        "INFO": "\033[94m",      # Blue
        "SUCCESS": "\033[92m",   # Green
        "WARNING": "\033[93m",   # Yellow
        "ERROR": "\033[91m",     # Red
        "AGENT": "\033[95m",     # Magenta
        "GRAPH": "\033[96m",     # Cyan
    }
    reset = "\033[0m"
    color = colors.get(level, "\033[0m")
    print(f"{color}[{timestamp}] [{level}] {message}{reset}")


# Define the state schema for our graph
class DocumentState(TypedDict):
    """State that flows through the agent graph."""
    document_content: str
    document_chunks: List[str]
    metadata: Dict[str, Any]
    summary: Dict[str, Any]
    action_items: List[Dict[str, Any]]
    risks_and_open_issues: List[Dict[str, Any]]
    current_agent: str
    processing_complete: bool
    errors: List[str]


def create_shared_memory(
    full_document: str,
    chunks: List[str],
    metadata: Dict[str, Any]
) -> Dict[str, Any]:
    """Create the shared memory structure for agents."""
    return {
        "full_document": full_document,
        "document_chunks": chunks,
        "metadata": metadata,
        "factual_memory": {},
        "terminology": {}
    }


def chunk_document(content: str, chunk_size: int = 4000, overlap: int = 200) -> List[str]:
    """Split document into chunks for processing."""
    if len(content) <= chunk_size:
        return [content]
    
    chunks = []
    sentences = re.split(r'(?<=[.!?])\s+', content)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    current_chunk = []
    current_length = 0
    
    for sentence in sentences:
        sentence_length = len(sentence)
        
        if current_length + sentence_length > chunk_size and current_chunk:
            chunks.append(' '.join(current_chunk))
            # Keep some overlap
            overlap_sentences = []
            overlap_length = 0
            for s in reversed(current_chunk):
                if overlap_length + len(s) > overlap:
                    break
                overlap_sentences.insert(0, s)
                overlap_length += len(s)
            current_chunk = overlap_sentences + [sentence]
            current_length = sum(len(s) for s in current_chunk)
        else:
            current_chunk.append(sentence)
            current_length += sentence_length
    
    if current_chunk:
        chunks.append(' '.join(current_chunk))
    
    return chunks


class LangGraphOrchestrator:
    """
    LangGraph-based Multi-Agent Orchestrator with terminal logging.
    Uses function-based document processor with image analysis support.
    """
    
    def __init__(self, chunk_size: int = 4000):
        log("=" * 60, "GRAPH")
        log("🚀 Initializing LangGraph Orchestrator", "GRAPH")
        log("=" * 60, "GRAPH")
        
        self.chunk_size = chunk_size
        log(f"📄 Document Processor initialized (chunk_size={chunk_size})", "INFO")
        
        # Initialize agents
        self.summary_agent = SummaryAgent()
        log("📝 Summary Agent initialized", "AGENT")
        
        self.action_agent = ActionAgent()
        log("✅ Action Agent initialized", "AGENT")
        
        self.risk_agent = RiskAgent()
        log("⚠️  Risk Agent initialized", "AGENT")
        
        # Build the graph
        self.graph = self._build_graph()
        log("🔀 LangGraph workflow compiled successfully", "SUCCESS")
        log("-" * 60, "GRAPH")
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        log("Building LangGraph state machine...", "GRAPH")
        
        workflow = StateGraph(DocumentState)
        
        # Add nodes
        workflow.add_node("summary_agent", self._run_summary_agent)
        log("  └─ Added node: summary_agent", "GRAPH")
        
        workflow.add_node("action_agent", self._run_action_agent)
        log("  └─ Added node: action_agent", "GRAPH")
        
        workflow.add_node("risk_agent", self._run_risk_agent)
        log("  └─ Added node: risk_agent", "GRAPH")
        
        workflow.add_node("merger", self._merge_outputs)
        log("  └─ Added node: merger", "GRAPH")
        
        # Define edges
        workflow.set_entry_point("summary_agent")
        workflow.add_edge("summary_agent", "action_agent")
        workflow.add_edge("action_agent", "risk_agent")
        workflow.add_edge("risk_agent", "merger")
        workflow.add_edge("merger", END)
        
        log("  └─ Edges: summary → action → risk → merger → END", "GRAPH")
        
        return workflow.compile()
    
    def _run_summary_agent(self, state: DocumentState) -> Dict[str, Any]:
        """Node: Run the Summary Agent."""
        log("=" * 50, "AGENT")
        log("📝 SUMMARY AGENT - Starting", "AGENT")
        log("=" * 50, "AGENT")
        
        try:
            shared_memory = create_shared_memory(
                full_document=state["document_content"],
                chunks=state["document_chunks"],
                metadata=state["metadata"]
            )
            self.summary_agent.set_shared_memory(shared_memory)
            
            log(f"  📊 Processing {len(state['document_chunks'])} chunks...", "INFO")
            summary = self.summary_agent.process()
            
            log(f"  ✓ Overview: {len(summary.get('overview', ''))} chars", "SUCCESS")
            log(f"  ✓ Key Decisions: {len(summary.get('key_decisions', []))} found", "SUCCESS")
            log(f"  ✓ Constraints: {len(summary.get('constraints', []))} found", "SUCCESS")
            log("📝 SUMMARY AGENT - Complete", "SUCCESS")
            
            return {
                "summary": summary,
                "current_agent": "summary_agent"
            }
        except Exception as e:
            log(f"❌ Summary Agent Error: {str(e)}", "ERROR")
            return {
                "summary": {"overview": "", "key_decisions": [], "constraints": []},
                "errors": state.get("errors", []) + [f"Summary Agent Error: {str(e)}"],
                "current_agent": "summary_agent"
            }
    
    def _run_action_agent(self, state: DocumentState) -> Dict[str, Any]:
        """Node: Run the Action Agent."""
        log("=" * 50, "AGENT")
        log("✅ ACTION AGENT - Starting", "AGENT")
        log("=" * 50, "AGENT")
        
        try:
            shared_memory = create_shared_memory(
                full_document=state["document_content"],
                chunks=state["document_chunks"],
                metadata=state["metadata"]
            )
            self.action_agent.set_shared_memory(shared_memory)
            
            log(f"  🔍 Scanning for action items...", "INFO")
            action_items = self.action_agent.process()
            
            log(f"  ✓ Action Items: {len(action_items)} found", "SUCCESS")
            for i, item in enumerate(action_items[:3], 1):
                log(f"    └─ {item['task_id']}: {item['description'][:50]}...", "INFO")
            if len(action_items) > 3:
                log(f"    └─ ... and {len(action_items) - 3} more", "INFO")
            
            log("✅ ACTION AGENT - Complete", "SUCCESS")
            
            return {
                "action_items": action_items,
                "current_agent": "action_agent"
            }
        except Exception as e:
            log(f"❌ Action Agent Error: {str(e)}", "ERROR")
            return {
                "action_items": [],
                "errors": state.get("errors", []) + [f"Action Agent Error: {str(e)}"],
                "current_agent": "action_agent"
            }
    
    def _run_risk_agent(self, state: DocumentState) -> Dict[str, Any]:
        """Node: Run the Risk Agent."""
        log("=" * 50, "AGENT")
        log("⚠️  RISK AGENT - Starting", "AGENT")
        log("=" * 50, "AGENT")
        
        try:
            shared_memory = create_shared_memory(
                full_document=state["document_content"],
                chunks=state["document_chunks"],
                metadata=state["metadata"]
            )
            self.risk_agent.set_shared_memory(shared_memory)
            
            log(f"  🔍 Scanning for risks and open issues...", "INFO")
            risks = self.risk_agent.process()
            
            log(f"  ✓ Risks/Issues: {len(risks)} found", "SUCCESS")
            for i, risk in enumerate(risks[:3], 1):
                log(f"    └─ {risk['issue_id']}: [{risk['type']}] {risk['description'][:40]}...", "INFO")
            if len(risks) > 3:
                log(f"    └─ ... and {len(risks) - 3} more", "INFO")
            
            log("⚠️  RISK AGENT - Complete", "SUCCESS")
            
            return {
                "risks_and_open_issues": risks,
                "current_agent": "risk_agent"
            }
        except Exception as e:
            log(f"❌ Risk Agent Error: {str(e)}", "ERROR")
            return {
                "risks_and_open_issues": [],
                "errors": state.get("errors", []) + [f"Risk Agent Error: {str(e)}"],
                "current_agent": "risk_agent"
            }
    
    def _merge_outputs(self, state: DocumentState) -> Dict[str, Any]:
        """Node: Merge and validate all agent outputs."""
        log("=" * 50, "GRAPH")
        log("🔀 MERGER - Validating & Merging Outputs", "GRAPH")
        log("=" * 50, "GRAPH")
        
        action_descriptions = {
            item["description"].lower()[:50]
            for item in state.get("action_items", [])
        }
        
        filtered_risks = []
        duplicates_removed = 0
        
        for risk in state.get("risks_and_open_issues", []):
            risk_desc = risk["description"].lower()[:50]
            is_duplicate = any(
                self._similarity_score(risk_desc, action_desc) > 0.7
                for action_desc in action_descriptions
            )
            if not is_duplicate:
                filtered_risks.append(risk)
            else:
                duplicates_removed += 1
        
        for i, risk in enumerate(filtered_risks, 1):
            risk["issue_id"] = f"R{i}"
        
        log(f"  ✓ Duplicates removed: {duplicates_removed}", "INFO")
        log(f"  ✓ Final risks count: {len(filtered_risks)}", "SUCCESS")
        log("🔀 MERGER - Complete", "SUCCESS")
        
        return {
            "risks_and_open_issues": filtered_risks,
            "processing_complete": True,
            "current_agent": "merger"
        }
    
    def _similarity_score(self, text1: str, text2: str) -> float:
        """Calculate simple Jaccard similarity."""
        words1 = set(text1.split())
        words2 = set(text2.split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        
        return intersection / union if union > 0 else 0.0
    
    def process_bytes(self, file_bytes: bytes, filename: str) -> Dict[str, Any]:
        """
        Process document bytes through the agent graph.
        Uses the new function-based document processor with built-in caching.
        """
        log("=" * 60, "INFO")
        log(f"📁 Processing uploaded file: {filename}", "INFO")
        log(f"   Size: {len(file_bytes) / 1024:.1f} KB", "INFO")
        log("=" * 60, "INFO")
        
        # Use the new document processor with caching
        content, was_cached, file_hash = process_document_with_cache(file_bytes, filename)
        
        if was_cached:
            log(f"⚡ Cache hit! Using cached extraction for hash: {file_hash[:16]}...", "SUCCESS")
        else:
            log(f"� New file processed, hash: {file_hash[:16]}...", "INFO")
        
        log(f"  ✓ Extracted: {len(content)} chars, {len(content.split())} words", "SUCCESS")
        
        metadata = {
            "filename": filename,
            "size_bytes": len(file_bytes),
            "char_count": len(content),
            "word_count": len(content.split()),
            "file_hash": file_hash,
            "was_cached": was_cached
        }
        
        return self._process_document(content, metadata)
    
    def process_text(self, text: str, source_name: str = "direct_input") -> Dict[str, Any]:
        """Process text input through the agent graph."""
        log("=" * 60, "INFO")
        log(f"📝 Processing direct text input", "INFO")
        log(f"   Length: {len(text)} chars, {len(text.split())} words", "INFO")
        log("=" * 60, "INFO")
        
        metadata = {
            "filename": source_name,
            "char_count": len(text),
            "word_count": len(text.split())
        }
        
        return self._process_document(text, metadata)
    
    def _process_document(self, content: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Run the document through the LangGraph workflow."""
        chunks = chunk_document(content, self.chunk_size)
        log(f"📦 Document chunked into {len(chunks)} parts", "INFO")
        
        initial_state: DocumentState = {
            "document_content": content,
            "document_chunks": chunks,
            "metadata": metadata,
            "summary": {},
            "action_items": [],
            "risks_and_open_issues": [],
            "current_agent": "",
            "processing_complete": False,
            "errors": []
        }
        
        log("", "INFO")
        log("🔄 Starting LangGraph workflow execution...", "GRAPH")
        log("", "INFO")
        
        final_state = self.graph.invoke(initial_state)
        
        log("", "INFO")
        log("=" * 60, "SUCCESS")
        log("🎉 WORKFLOW COMPLETE!", "SUCCESS")
        log("=" * 60, "SUCCESS")
        log(f"  📝 Summary: {len(final_state.get('summary', {}).get('overview', ''))} char overview", "SUCCESS")
        log(f"  ✅ Actions: {len(final_state.get('action_items', []))} items", "SUCCESS")
        log(f"  ⚠️  Risks: {len(final_state.get('risks_and_open_issues', []))} issues", "SUCCESS")
        log("", "INFO")
        
        return {
            "summary": final_state.get("summary", {
                "overview": "",
                "key_decisions": [],
                "constraints": []
            }),
            "action_items": final_state.get("action_items", []),
            "risks_and_open_issues": final_state.get("risks_and_open_issues", [])
        }
