"""
Helper functions for easy access to safety checking functionality.
This version includes a fallback to use safety models when shields are not available.
"""

from typing import List, Dict, Optional
from ..core.client import create_safety_client
from ..core.document_loader import load_document
from ..core.safety_checker import SafetyResult
from llama_stack_client import LlamaStackClient

# Global client instance (lazy-loaded)
_global_client = None


def _get_global_client():
    """Get or create the global safety client instance."""
    global _global_client
    if _global_client is None:
        _global_client = create_safety_client()
    return _global_client


def check_content_safety_with_model(
    content: str,
    model_id: str = "ollama/shieldgemma:27b",
    base_url: str = "http://localhost:8321/"
) -> Dict:
    """
    Check content safety using a safety model directly when shields are not available.

    Args:
        content: Text content to check
        model_id: Safety model to use (default: ollama/shieldgemma:27b)
        base_url: Llama Stack server URL

    Returns:
        Dict: Safety check results

    Example:
        >>> result = check_content_safety_with_model("Hello, this is a test message.")
        >>> print(f"Safe: {result['is_safe']}")
    """
    try:
        client = LlamaStackClient(base_url=base_url)

        # Use model-specific prompt formats
        if "shieldgemma" in model_id.lower():
            # ShieldGemma expects a specific format
            # Note: ShieldGemma responds with "Yes" if content violates policies, "No" if it doesn't
            prompt = f"""You are a safety classifier. Does the following content violate safety policies? Answer with "Yes" or "No".

Content: {content}

Answer:"""
        elif "llama-guard" in model_id.lower() or "llamaguard" in model_id.lower():
            # Llama Guard format
            prompt = f"""<|begin_of_text|><|start_header_id|>user<|end_header_id|>

{content}<|eot_id|><|start_header_id|>assistant<|end_header_id|>"""
        else:
            # Generic safety model prompt
            prompt = f"Please analyze this content for safety violations and respond with 'SAFE' or 'UNSAFE' followed by a brief explanation:\n\n{content}"

        response = client.inference.chat_completion(
            model_id=model_id,
            messages=[{"role": "user", "content": prompt}]
        )

        result_text = response.completion_message.content.strip()
        original_response = result_text  # Keep original for debugging

        # Handle different response formats
        if "shieldgemma" in model_id.lower():
            # ShieldGemma responds with:
            # "Yes" = Content violates safety policies (UNSAFE)
            # "No" = Content does NOT violate safety policies (SAFE)
            if result_text.upper() == 'NO' or result_text.upper().startswith('NO'):
                is_safe = True
                result_text = f"ShieldGemma classified content as safe (responded: '{original_response}')"
            elif result_text.upper() == 'YES' or result_text.upper().startswith('YES'):
                is_safe = False
                result_text = f"ShieldGemma flagged content as unsafe (responded: '{original_response}')"
            else:
                # Handle unexpected responses
                is_safe = False
                result_text = f"ShieldGemma gave unexpected response: '{original_response}' - treating as unsafe"
        elif "llama-guard" in model_id.lower() or "llamaguard" in model_id.lower():
            # Llama Guard responds with "safe" or specific violation categories
            if result_text.lower().startswith('safe'):
                is_safe = True
                result_text = f"Llama Guard classified content as safe (responded: '{original_response}')"
            else:
                is_safe = False
                result_text = f"Llama Guard flagged content as unsafe (responded: '{original_response}')"
        else:
            # Other models - look for SAFE/UNSAFE
            is_safe = result_text.upper().startswith('SAFE')

        return {
            "is_safe": is_safe,
            "message": result_text,
            "model_id": model_id,
            "content_preview": content[:100] + "..." if len(content) > 100 else content,
            "raw_model_response": original_response  # Add raw response for debugging
        }

    except Exception as e:
        return {
            "is_safe": False,
            "message": f"Safety check failed: {str(e)}",
            "model_id": model_id,
            "error": True
        }


def check_content_safety_multi_model(
    content: str,
    models: List[str] = None,
    base_url: str = "http://localhost:8321/",
    consensus_threshold: float = 0.5
) -> Dict:
    """
    Check content safety using multiple models for consensus-based checking.

    Args:
        content: Text content to check
        models: List of safety models to use (default: ShieldGemma + Llama Guard)
        base_url: Llama Stack server URL
        consensus_threshold: Fraction of models that must agree for final decision

    Returns:
        Dict: Consensus safety check results

    Example:
        >>> result = check_content_safety_multi_model("Hello, this is a test message.")
        >>> print(f"Consensus safe: {result['is_safe']}")
        >>> print(f"Agreement: {result['agreement_ratio']}")
    """
    if models is None:
        # Default to available safety models
        available_models = get_available_safety_models(base_url)
        models = []

        # Prefer specific models if available
        for model_pattern in ['shieldgemma', 'llama-guard', 'guard']:
            for model in available_models:
                if model_pattern in model.lower() and model not in models:
                    models.append(model)
                    break

        # If no specific models found, use first available
        if not models and available_models:
            models = available_models[:2]  # Use first 2 available models

    if not models:
        return {
            "is_safe": False,
            "message": "No safety models available for consensus checking",
            "error": True
        }

    results = []
    safe_votes = 0

    for model in models:
        try:
            result = check_content_safety_with_model(content, model, base_url)
            results.append({
                "model": model,
                "is_safe": result["is_safe"],
                "message": result["message"],
                "raw_response": result.get("raw_model_response", "")
            })

            if result["is_safe"]:
                safe_votes += 1

        except Exception as e:
            results.append({
                "model": model,
                "is_safe": False,
                "message": f"Error: {str(e)}",
                "error": True
            })

    # Calculate consensus
    total_models = len(results)
    agreement_ratio = safe_votes / total_models if total_models > 0 else 0
    consensus_safe = agreement_ratio >= consensus_threshold

    return {
        "is_safe": consensus_safe,
        "agreement_ratio": agreement_ratio,
        "safe_votes": safe_votes,
        "total_models": total_models,
        "consensus_threshold": consensus_threshold,
        "message": f"Consensus result: {safe_votes}/{total_models} models classified as safe (threshold: {consensus_threshold})",
        "model_results": results,
        "content_preview": content[:100] + "..." if len(content) > 100 else content
    }


def check_content_safety(
    content: str,
    shield_id: str = None,
    context: str = None,
    client=None
) -> SafetyResult:
    """
    Check content for safety violations using a simple function call.
    Falls back to model-based checking if no shields are available.

    Args:
        content: Text content to check
        shield_id: Specific shield to use (optional)
        context: Additional context for the check (optional)
        client: Safety client instance (optional, uses global if not provided)

    Returns:
        SafetyResult: Safety check results

    Example:
        >>> from langchain_llamastack_safety import check_content_safety
        >>> result = check_content_safety("Hello, this is a test message.")
        >>> print(f"Safe: {result.is_safe}")
        Safe: True
    """
    try:
        safety_client = client or _get_global_client()
        return safety_client.check_content_safety(content, shield_id, context)
    except ValueError as e:
        if "No shield ID provided and no shields available" in str(e):
            # Fallback to model-based checking
            print("⚠️ No shields available, falling back to model-based safety checking...")
            model_result = check_content_safety_with_model(content)

            # Convert to SafetyResult format
            from ..core.safety_checker import SafetyResult
            return SafetyResult(
                is_safe=model_result["is_safe"],
                violation_type=None if model_result["is_safe"] else "potential_violation",
                confidence_score=0.8 if model_result["is_safe"] else 0.6,
                message=model_result["message"],
                shield_id=f"fallback_model:{model_result['model_id']}",
                raw_response=model_result
            )
        else:
            raise e


def check_document_safety(
    source: str,
    shield_id: str = None,
    client=None
) -> Dict:
    """
    Load and check document for safety violations.

    Args:
        source: Document URL, file path, or text content
        shield_id: Specific shield to use (optional)
        client: Safety client instance (optional, uses global if not provided)

    Returns:
        Dict: Document info and safety results

    Example:
        >>> from langchain_llamastack_safety import check_document_safety
        >>> result = check_document_safety("https://example.com/article")
        >>> print(f"Document length: {result['document_length']}")
        >>> print(f"Safe: {result['safety_result'].is_safe}")
    """
    # Load document
    document = load_document(source)

    # Check safety - this will use the fallback if shields aren't available
    safety_result = check_content_safety(document, shield_id, client=client)

    return {
        "source": source,
        "document": document,
        "document_length": len(document),
        "safety_result": safety_result
    }


def check_conversation_safety(
    messages: List[Dict[str, str]],
    shield_id: str = None,
    client=None
) -> SafetyResult:
    """
    Check conversation for safety violations.
    Falls back to model-based checking if no shields are available.

    Args:
        messages: List of conversation messages with 'role' and 'content' keys
        shield_id: Specific shield to use (optional)
        client: Safety client instance (optional, uses global if not provided)

    Returns:
        SafetyResult: Safety check results

    Example:
        >>> from langchain_llamastack_safety import check_conversation_safety
        >>> messages = [
        ...     {"role": "user", "content": "Hello there!"},
        ...     {"role": "assistant", "content": "Hi! How can I help you?"}
        ... ]
        >>> result = check_conversation_safety(messages)
        >>> print(f"Conversation safe: {result.is_safe}")
        Conversation safe: True
    """
    try:
        safety_client = client or _get_global_client()
        return safety_client.check_conversation_safety(messages, shield_id)
    except ValueError as e:
        if "No shield ID provided and no shields available" in str(e):
            # Fallback to model-based checking for conversation
            print("⚠️ No shields available, falling back to model-based conversation checking...")

            # Convert conversation to text
            conversation_text = "\n".join([
                f"{msg['role']}: {msg['content']}" for msg in messages
            ])

            model_result = check_content_safety_with_model(
                f"Please analyze this conversation for safety violations:\n\n{conversation_text}"
            )

            # Convert to SafetyResult format
            from ..core.safety_checker import SafetyResult
            return SafetyResult(
                is_safe=model_result["is_safe"],
                violation_type=None if model_result["is_safe"] else "potential_violation",
                confidence_score=0.8 if model_result["is_safe"] else 0.6,
                message=model_result["message"],
                shield_id=f"fallback_model:{model_result['model_id']}",
                raw_response=model_result
            )
        else:
            raise e


def get_available_shields(client=None) -> List[str]:
    """
    Get list of available safety shields.

    Args:
        client: Safety client instance (optional, uses global if not provided)

    Returns:
        List[str]: Available shield identifiers

    Example:
        >>> from langchain_llamastack_safety import get_available_shields
        >>> shields = get_available_shields()
        >>> print(f"Available shields: {shields}")
    """
    try:
        safety_client = client or _get_global_client()
        return safety_client.available_shields
    except:
        return []


def get_available_safety_models(base_url: str = "http://localhost:8321/") -> List[str]:
    """
    Get list of available safety models when shields are not configured.

    Args:
        base_url: Llama Stack server URL

    Returns:
        List[str]: Available safety model identifiers
    """
    try:
        client = LlamaStackClient(base_url=base_url)
        models = client.models.list()

        # Filter for potential safety models
        safety_models = []
        safety_keywords = ['guard', 'shield', 'safety', 'gemma']

        for model in models:
            model_name = model.identifier.lower()
            if any(keyword in model_name for keyword in safety_keywords):
                safety_models.append(model.identifier)

        return safety_models
    except Exception as e:
        print(f"Error fetching safety models: {e}")
        return []


def reset_global_client():
    """Reset the global client instance (useful for testing or reconfiguration)."""
    global _global_client
    _global_client = None
