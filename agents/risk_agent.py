"""
Agent 3: Risk & Open-Issues Agent (OpenAI-Powered)
Identifies unresolved questions, missing data, assumptions, and potential risks.
"""

import re
import json
from typing import Dict, Any, List
from .base_agent import BaseAgent


class RiskAgent(BaseAgent):
    """
    Risk & Open-Issues Agent powered by OpenAI.
    
    Objective: Identify and categorize:
    - Risks (potential problems)
    - Open questions (unresolved queries)
    - Assumptions (things taken for granted)
    """
    
    def __init__(self):
        super().__init__(agent_id="risk_agent", name="Risk & Open-Issues Agent")
        
        self.system_prompt = """You are an expert at identifying risks, open questions, and assumptions in documents.

Your task is to find ALL potential issues that need attention:
1. RISKS: Potential problems, challenges, or threats mentioned
2. OPEN QUESTIONS: Unresolved questions or things that need clarification
3. ASSUMPTIONS: Things assumed to be true but not verified

For each issue, determine:
- type: "risk", "open_question", or "assumption"
- description: Clear description of the issue
- severity: "low", "medium", or "high"
- impacted_area: What area this affects (technical, timeline, budget, legal, general, etc.)

RULES:
- Be thorough - identify even subtle risks
- Don't report action items (that's for another agent)
- Focus on uncertainties and potential problems

OUTPUT FORMAT (JSON array):
[
    {
        "issue_id": "R1",
        "type": "risk",
        "description": "Integration with legacy system may cause compatibility issues",
        "severity": "high",
        "impacted_area": "technical"
    },
    ...
]

Return ONLY valid JSON array, no other text. If no issues found, return empty array []."""
    
    def process(self) -> List[Dict[str, Any]]:
        """Process document and extract risks using OpenAI."""
        full_document = self.get_full_document()
        
        if not full_document:
            return []
        
        if self.ai_enabled:
            return self._process_with_ai(full_document)
        else:
            return self._process_rule_based(full_document)
    
    def _process_with_ai(self, document: str) -> List[Dict[str, Any]]:
        """Process using OpenAI."""
        max_chars = 12000
        if len(document) > max_chars:
            document = document[:max_chars] + "\n\n[Document truncated...]"
        
        user_prompt = f"Identify all risks, open questions, and assumptions in this document:\n\n{document}"
        
        response = self.call_openai(self.system_prompt, user_prompt)
        
        if response:
            try:
                result = json.loads(response)
                if isinstance(result, list):
                    risks = []
                    for i, item in enumerate(result):
                        risks.append({
                            "issue_id": item.get("issue_id", f"R{i+1}"),
                            "type": item.get("type", "risk"),
                            "description": item.get("description", ""),
                            "severity": item.get("severity", "medium"),
                            "impacted_area": item.get("impacted_area", "general")
                        })
                    return risks
            except json.JSONDecodeError:
                print("    ⚠️ Failed to parse JSON, using rule-based extraction")
                return self._process_rule_based(document)
        
        return self._process_rule_based(document)
    
    def _process_rule_based(self, document: str) -> List[Dict[str, Any]]:
        """Fallback rule-based processing."""
        risks = []
        issue_id = 1
        
        sentences = self._split_sentences(document)
        
        for sentence in sentences:
            result = self._classify_sentence(sentence)
            if result:
                risks.append({
                    "issue_id": f"R{issue_id}",
                    "type": result["type"],
                    "description": sentence.strip(),
                    "severity": result["severity"],
                    "impacted_area": result["area"]
                })
                issue_id += 1
        
        return risks[:20]  # Limit results
    
    def _classify_sentence(self, sentence: str) -> Dict[str, str]:
        """Classify a sentence as risk, question, or assumption."""
        lower = sentence.lower()
        
        # Risk indicators
        risk_keywords = [
            "risk", "concern", "issue", "problem", "challenge", "threat",
            "danger", "warning", "caution", "might fail", "could fail"
        ]
        
        # Question indicators
        question_keywords = [
            "?", "unclear", "unknown", "tbd", "to be determined",
            "need to clarify", "need confirmation", "pending", "open question"
        ]
        
        # Assumption indicators
        assumption_keywords = [
            "assume", "assuming", "assumption", "expect", "expecting",
            "should be", "likely", "probably", "presumably"
        ]
        
        # Check for questions
        for kw in question_keywords:
            if kw in lower:
                return {
                    "type": "open_question",
                    "severity": "medium",
                    "area": self._detect_area(sentence)
                }
        
        # Check for risks
        for kw in risk_keywords:
            if kw in lower:
                return {
                    "type": "risk",
                    "severity": self._assess_severity(sentence),
                    "area": self._detect_area(sentence)
                }
        
        # Check for assumptions
        for kw in assumption_keywords:
            if kw in lower:
                return {
                    "type": "assumption",
                    "severity": "low",
                    "area": self._detect_area(sentence)
                }
        
        return None
    
    def _assess_severity(self, sentence: str) -> str:
        """Assess severity of a risk."""
        lower = sentence.lower()
        
        high_words = ["critical", "severe", "major", "significant", "urgent", "blocker"]
        low_words = ["minor", "small", "slight", "possible", "potential"]
        
        for word in high_words:
            if word in lower:
                return "high"
        
        for word in low_words:
            if word in lower:
                return "low"
        
        return "medium"
    
    def _detect_area(self, sentence: str) -> str:
        """Detect impacted area."""
        lower = sentence.lower()
        
        areas = {
            "technical": ["api", "code", "system", "database", "integration", "bug", "error"],
            "timeline": ["deadline", "schedule", "delay", "time", "sprint", "milestone"],
            "budget": ["cost", "budget", "expense", "price", "funding"],
            "legal": ["compliance", "regulation", "legal", "privacy", "gdpr", "contract"],
            "security": ["security", "vulnerability", "attack", "breach", "auth"]
        }
        
        for area, keywords in areas.items():
            for kw in keywords:
                if kw in lower:
                    return area
        
        return "general"
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        text = re.sub(r'(?<=[.!?])\s+', '\n', text)
        return [s.strip() for s in text.split('\n') if s.strip()]
    
    def validate_output(self, output: List[Dict[str, Any]]) -> bool:
        """Validate risks output."""
        if not isinstance(output, list):
            return False
        
        for item in output:
            if not isinstance(item, dict):
                return False
            required = ["issue_id", "type", "description", "severity", "impacted_area"]
            if not all(key in item for key in required):
                return False
        
        return True
