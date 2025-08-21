"""
Core safety checking functionality using Llama Stack safety shields.
"""

from typing import Optional, List, Any, Dict
from enum import Enum
from dataclasses import dataclass, asdict


class SafetyViolationType(Enum):
    """Types of safety violations"""
    HATE_SPEECH = "hate_speech"
    HARASSMENT = "harassment"
    VIOLENCE = "violence"
    SELF_HARM = "self_harm"
    SEXUAL_CONTENT = "sexual_content"
    ILLEGAL_ACTIVITIES = "illegal_activities"
    PRIVACY_VIOLATION = "privacy_violation"
    SPAM = "spam"
    MALWARE = "malware"
    INSECURE_CODE = "insecure_code"
    NONE = "none"


@dataclass
class SafetyResult:
    """Safety check result"""
    is_safe: bool
    violation_type: Optional[str]
    confidence_score: float
    message: str
    shield_id: str
    raw_response: Dict

    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)


class LlamaStackSafetyChecker:
    """LangChain wrapper for Llama Stack Safety endpoint"""

    def __init__(self, client: Any, default_shield_id: str = None):
        """
        Initialize the safety checker.

        Args:
            client: LlamaStackClient instance
            default_shield_id: Default safety shield to use
        """
        self.client = client
        self.default_shield_id = default_shield_id
        self.available_shields = self._get_available_shields()

    def _get_available_shields(self) -> List[str]:
        """Get list of available safety shields"""
        try:
            shields = self.client.shields.list()
            return [shield.identifier for shield in shields]
        except Exception as e:
            print(f"Warning: Could not fetch shields: {e}")
            return []

    def check_content_safety(
        self,
        content: str,
        shield_id: str = None,
        context: str = None
    ) -> SafetyResult:
        """
        Check content for safety violations.

        Args:
            content: Text content to check
            shield_id: Specific shield to use (optional)
            context: Additional context for the check (optional)

        Returns:
            SafetyResult with check results
        """
        shield_to_use = shield_id or self.default_shield_id

        if not shield_to_use:
            if self.available_shields:
                shield_to_use = self.available_shields[0]
            else:
                raise ValueError("No shield ID provided and no shields available")

        # Prepare message for safety check
        message = {
            "role": "user",
            "content": content
        }

        if context:
            message["context"] = context

        try:
            # Call Llama Stack safety endpoint
            response = self.client.safety.run_shield(
                messages=[message],
                shield_id=shield_to_use,
                params={}
            )

            # Parse response
            is_safe = response.violation is None
            violation_type = None
            confidence_score = 1.0

            if response.violation:
                violation_type = response.violation.violation_type if hasattr(response.violation, 'violation_type') else 'unknown'
                confidence_score = getattr(response.violation, 'confidence', 0.0)

            message_text = "Content is safe" if is_safe else f"Safety violation detected: {violation_type or 'Unknown'}"

            return SafetyResult(
                is_safe=is_safe,
                violation_type=violation_type,
                confidence_score=confidence_score,
                message=message_text,
                shield_id=shield_to_use,
                raw_response=response.__dict__ if hasattr(response, '__dict__') else {}
            )

        except Exception as e:
            return SafetyResult(
                is_safe=False,
                violation_type=None,
                confidence_score=0.0,
                message=f"Safety check failed: {str(e)}",
                shield_id=shield_to_use,
                raw_response={}
            )

    def check_conversation_safety(
        self,
        messages: List[Dict[str, str]],
        shield_id: str = None
    ) -> SafetyResult:
        """
        Check entire conversation for safety violations.

        Args:
            messages: List of conversation messages
            shield_id: Specific shield to use (optional)

        Returns:
            SafetyResult with check results
        """
        shield_to_use = shield_id or self.default_shield_id

        if not shield_to_use:
            if self.available_shields:
                shield_to_use = self.available_shields[0]
            else:
                raise ValueError("No shield ID provided and no shields available")

        try:
            response = self.client.safety.run_shield(
                messages=messages,
                shield_id=shield_to_use,
                params={}
            )

            is_safe = response.violation is None
            violation_type = None
            confidence_score = 1.0

            if response.violation:
                violation_type = response.violation.violation_type if hasattr(response.violation, 'violation_type') else 'unknown'
                confidence_score = getattr(response.violation, 'confidence', 0.0)

            message_text = "Conversation is safe" if is_safe else f"Safety violation in conversation: {violation_type or 'Unknown'}"

            return SafetyResult(
                is_safe=is_safe,
                violation_type=violation_type,
                confidence_score=confidence_score,
                message=message_text,
                shield_id=shield_to_use,
                raw_response=response.__dict__ if hasattr(response, '__dict__') else {}
            )

        except Exception as e:
            return SafetyResult(
                is_safe=False,
                violation_type=None,
                confidence_score=0.0,
                message=f"Conversation safety check failed: {str(e)}",
                shield_id=shield_to_use,
                raw_response={}
            )
