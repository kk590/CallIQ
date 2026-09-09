from abc import ABC, abstractmethod
from typing import Tuple, Dict, Any, Optional
from utils.models import CallContext, AgentRole, Message

class BaseAgent(ABC):
    def __init__(self, role: AgentRole, name: str, description: str):
        self.role = role
        self.name = name
        self.description = description

    @abstractmethod
    def process_turn(
        self, 
        user_message: str, 
        context: CallContext, 
        llm_service: Any = None
    ) -> Tuple[str, Dict[str, Any]]:
        """
        Process user message within context and return agent response string 
        and metadata dictionary.
        """
        pass
