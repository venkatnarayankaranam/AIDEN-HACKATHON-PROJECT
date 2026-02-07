"""
Agent 1: Context-Aware Summary Agent (OpenAI-Powered)
Generates concise summaries preserving intent, constraints, decisions, and scope.
"""

import re
import json
from typing import Dict, Any, List
from .base_agent import BaseAgent


class SummaryAgent(BaseAgent):
    """
    Context-Aware Summary Agent powered by OpenAI.
    
    Objective: Generate a concise but complete summary preserving:
    - Intent
    - Constraints
    - Decisions made
    - Scope boundaries
    """
    
    def __init__(self):
        super().__init__(agent_id="summary_agent", name="Context-Aware Summary Agent")
        
        self.system_prompt = """You are an expert document analyst specializing in extracting structured summaries from complex documents.

Your task is to analyze the provided document and extract:
1. OVERVIEW: A concise 2-4 sentence summary capturing the main purpose and scope
2. KEY DECISIONS: Important decisions, agreements, or conclusions made
3. CONSTRAINTS: Limitations, requirements, boundaries, or conditions mentioned

RULES:
- Do NOT list action items or tasks (that's for another agent)
- Do NOT speculate or add information not in the document
- Preserve the factual tone of the original document
- Be concise but complete

OUTPUT FORMAT (JSON):
{
    "overview": "Brief 2-4 sentence overview of the document",
    "key_decisions": ["Decision 1", "Decision 2", ...],
    "constraints": ["Constraint 1", "Constraint 2", ...]
}

Return ONLY valid JSON, no other text."""
    
    def process(self) -> Dict[str, Any]:
        """Process document and generate structured summary using OpenAI."""
        full_document = self.get_full_document()
        
        if not full_document:
            return self._empty_result()
        
        # Use AI if available, otherwise fall back to rule-based
        if self.ai_enabled:
            return self._process_with_ai(full_document)
        else:
            return self._process_rule_based(full_document)
    
    def _process_with_ai(self, document: str) -> Dict[str, Any]:
        """Process using OpenAI."""
        # Truncate if too long (token limits)
        max_chars = 12000
        if len(document) > max_chars:
            document = document[:max_chars] + "\n\n[Document truncated...]"
        
        user_prompt = f"Analyze this document and extract the summary:\n\n{document}"
        
        response = self.call_openai(self.system_prompt, user_prompt)
        
        if response:
            try:
                # Parse JSON response
                result = json.loads(response)
                return {
                    "overview": result.get("overview", ""),
                    "key_decisions": result.get("key_decisions", []),
                    "constraints": result.get("constraints", [])
                }
            except json.JSONDecodeError:
                print("    ⚠️ Failed to parse JSON, using rule-based extraction")
                return self._process_rule_based(document)
        
        return self._process_rule_based(document)
    
    def _process_rule_based(self, document: str) -> Dict[str, Any]:
        """Fallback rule-based processing."""
        overview = self._generate_overview(document)
        key_decisions = self._extract_decisions(document)
        constraints = self._extract_constraints(document)
        
        return {
            "overview": overview,
            "key_decisions": key_decisions,
            "constraints": constraints
        }
    
    def _generate_overview(self, text: str) -> str:
        """Generate overview by extracting key sentences."""
        if not text:
            return ""
        
        sentences = self._split_sentences(text)
        
        # Score and select top sentences
        scored = [(s, self._score_sentence(s)) for s in sentences]
        scored.sort(key=lambda x: x[1], reverse=True)
        top = [s[0] for s in scored[:5]]
        
        ordered = [s for s in sentences if s in top]
        return " ".join(ordered)
    
    def _score_sentence(self, sentence: str) -> float:
        """Score sentence importance."""
        score = 0.0
        lower = sentence.lower()
        
        keywords = ["must", "decided", "agreed", "constraint", "required", "goal", "objective"]
        for kw in keywords:
            if kw in lower:
                score += 2.0
        
        word_count = len(sentence.split())
        if word_count < 5:
            score -= 1.0
        elif word_count > 50:
            score -= 0.5
        
        return score
    
    def _extract_decisions(self, text: str) -> List[str]:
        """Extract decisions from text."""
        decisions = []
        keywords = ["decided", "agreed", "approved", "selected", "chosen", "will proceed"]
        
        for sentence in self._split_sentences(text):
            for kw in keywords:
                if kw in sentence.lower():
                    cleaned = sentence.strip()
                    if len(cleaned) > 10:
                        decisions.append(cleaned)
                    break
        
        return decisions[:10]
    
    def _extract_constraints(self, text: str) -> List[str]:
        """Extract constraints from text."""
        constraints = []
        keywords = ["must", "cannot", "required", "limit", "constraint", "deadline", "budget"]
        
        for sentence in self._split_sentences(text):
            for kw in keywords:
                if kw in sentence.lower():
                    cleaned = sentence.strip()
                    if len(cleaned) > 10:
                        constraints.append(cleaned)
                    break
        
        return constraints[:10]
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        text = re.sub(r'(?<=[.!?])\s+', '\n', text)
        return [s.strip() for s in text.split('\n') if s.strip()]
    
    def _empty_result(self) -> Dict[str, Any]:
        return {"overview": "", "key_decisions": [], "constraints": []}
    
    def validate_output(self, output: Dict[str, Any]) -> bool:
        """Validate summary output structure."""
        required = ["overview", "key_decisions", "constraints"]
        return all(key in output for key in required)
