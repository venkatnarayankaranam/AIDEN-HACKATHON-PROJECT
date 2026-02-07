"""
Base Agent with OpenAI Integration
Provides core functionality for all AI-powered agents.
"""

import os
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# OpenAI setup
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: OpenAI not installed. Install with: pip install openai")


class BaseAgent(ABC):
    """
    Abstract base class for all document intelligence agents.
    Provides OpenAI integration and shared memory access.
    """
    
    def __init__(self, agent_id: str, name: str):
        self.agent_id = agent_id
        self.name = name
        self.shared_memory: Dict[str, Any] = {}
        
        # Initialize OpenAI client
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        
        if OPENAI_AVAILABLE and self.api_key:
            self.client = OpenAI(api_key=self.api_key)
            self.ai_enabled = True
        else:
            self.client = None
            self.ai_enabled = False
    
    def set_shared_memory(self, memory: Dict[str, Any]) -> None:
        """Set the shared memory for this agent."""
        self.shared_memory = memory
    
    def get_full_document(self) -> str:
        """Get the full document from shared memory."""
        return self.shared_memory.get("full_document", "")
    
    def get_document_chunks(self) -> List[str]:
        """Get document chunks from shared memory."""
        return self.shared_memory.get("document_chunks", [])
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get document metadata from shared memory."""
        return self.shared_memory.get("metadata", {})
    
    def call_openai(self, system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
        """
        Call OpenAI API with the given prompts.
        
        Args:
            system_prompt: System/role instructions
            user_prompt: User message/document content
            temperature: Creativity level (0-1)
            
        Returns:
            AI response text
        """
        if not self.ai_enabled:
            return ""
        
        try:
            print(f"    🤖 Calling OpenAI ({self.model})...")
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=2000
            )
            
            result = response.choices[0].message.content
            print(f"    ✓ OpenAI response received ({len(result)} chars)")
            return result
            
        except Exception as e:
            print(f"    ❌ OpenAI Error: {str(e)}")
            return ""
    
    @abstractmethod
    def process(self) -> Any:
        """Process the document and return extracted information."""
        pass
    
    @abstractmethod
    def validate_output(self, output: Any) -> bool:
        """Validate the output structure."""
        pass
