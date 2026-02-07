"""
Agent 2: Action & Dependency Extraction Agent (OpenAI-Powered)
Extracts actionable tasks with metadata including owners, deadlines, and dependencies.
"""

import re
import json
from typing import Dict, Any, List
from .base_agent import BaseAgent


class ActionAgent(BaseAgent):
    """
    Action & Dependency Extraction Agent powered by OpenAI.
    
    Objective: Extract actionable tasks with:
    - Task descriptions
    - Owners (if mentioned)
    - Dependencies
    - Deadlines
    - Confidence levels
    """
    
    def __init__(self):
        super().__init__(agent_id="action_agent", name="Action & Dependency Extraction Agent")
        
        self.system_prompt = """You are an expert at extracting action items and tasks from documents.

Your task is to identify ALL actionable tasks mentioned in the document and extract:
1. description: Clear description of what needs to be done
2. owner: Person/team responsible (null if not mentioned)
3. dependency: What this task depends on (null if none)
4. deadline: Due date or timeframe (null if not mentioned)
5. confidence: How confident you are this is a real action item (high/medium/low)

RULES:
- Focus ONLY on actionable tasks, not general information
- Extract exact names/teams when mentioned
- Be specific about what the task entails
- Include both explicit tasks ("John will...") and implicit ones ("need to...")

OUTPUT FORMAT (JSON array):
[
    {
        "task_id": "A1",
        "description": "Complete the API integration",
        "owner": "Backend Team",
        "dependency": "Database schema finalized",
        "deadline": "End of Sprint",
        "confidence": "high"
    },
    ...
]

Return ONLY valid JSON array, no other text. If no actions found, return empty array []."""
    
    def process(self) -> List[Dict[str, Any]]:
        """Process document and extract action items using OpenAI."""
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
        
        user_prompt = f"Extract all action items from this document:\n\n{document}"
        
        response = self.call_openai(self.system_prompt, user_prompt)
        
        if response:
            try:
                result = json.loads(response)
                if isinstance(result, list):
                    # Ensure each item has required fields
                    actions = []
                    for i, item in enumerate(result):
                        actions.append({
                            "task_id": item.get("task_id", f"A{i+1}"),
                            "description": item.get("description", ""),
                            "owner": item.get("owner"),
                            "dependency": item.get("dependency"),
                            "deadline": item.get("deadline"),
                            "confidence": item.get("confidence", "medium")
                        })
                    return actions
            except json.JSONDecodeError:
                print("    ⚠️ Failed to parse JSON, using rule-based extraction")
                return self._process_rule_based(document)
        
        return self._process_rule_based(document)
    
    def _process_rule_based(self, document: str) -> List[Dict[str, Any]]:
        """Fallback rule-based processing."""
        actions = []
        action_id = 1
        
        # Action indicators
        keywords = [
            "need to", "must", "should", "will", "has to", "required to",
            "action:", "todo:", "task:", "complete", "implement", "create",
            "develop", "build", "design", "review", "submit", "prepare"
        ]
        
        sentences = self._split_sentences(document)
        
        for sentence in sentences:
            lower = sentence.lower()
            
            for keyword in keywords:
                if keyword in lower:
                    owner = self._extract_owner(sentence)
                    deadline = self._extract_deadline(sentence)
                    
                    actions.append({
                        "task_id": f"A{action_id}",
                        "description": sentence.strip(),
                        "owner": owner,
                        "dependency": None,
                        "deadline": deadline,
                        "confidence": "low"
                    })
                    action_id += 1
                    break
        
        return actions[:30]  # Limit results
    
    def _extract_owner(self, sentence: str) -> str:
        """Extract owner from sentence."""
        patterns = [
            r"(\w+(?:\s+\w+)?)\s+(?:will|should|must|needs to)",
            r"assigned to\s+(\w+(?:\s+\w+)?)",
            r"(\w+(?:\s+\w+)?)\s+is responsible"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                owner = match.group(1).strip()
                if owner.lower() not in ["the", "this", "that", "it", "we", "they"]:
                    return owner
        
        return None
    
    def _extract_deadline(self, sentence: str) -> str:
        """Extract deadline from sentence."""
        patterns = [
            r"by\s+([\w\s,]+(?:day|week|month|quarter|year|sprint|\d{1,2}/\d{1,2}))",
            r"due\s+([\w\s,]+)",
            r"deadline[:\s]+([\w\s,]+)",
            r"before\s+([\w\s,]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, sentence, re.IGNORECASE)
            if match:
                return match.group(1).strip()[:50]
        
        return None
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        text = re.sub(r'(?<=[.!?])\s+', '\n', text)
        return [s.strip() for s in text.split('\n') if s.strip()]
    
    def validate_output(self, output: List[Dict[str, Any]]) -> bool:
        """Validate action items output."""
        if not isinstance(output, list):
            return False
        
        for item in output:
            if not isinstance(item, dict):
                return False
            if "task_id" not in item or "description" not in item:
                return False
        
        return True
