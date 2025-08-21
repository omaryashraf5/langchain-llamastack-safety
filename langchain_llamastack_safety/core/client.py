"""
Client creation and initialization functionality.
"""

from llama_stack_client import LlamaStackClient
from .safety_checker import LlamaStackSafetyChecker


def create_safety_client(
    base_url: str = "http://localhost:8321/",
    default_shield_id: str = None
) -> LlamaStackSafetyChecker:
    """
    Create a configured safety checker client.

    Args:
        base_url: Llama Stack server URL
        default_shield_id: Default safety shield to use

    Returns:
        LlamaStackSafetyChecker: Configured safety checker instance

    Example:
        >>> safety_client = create_safety_client()
        >>> result = safety_client.check_content_safety("Hello world!")
        >>> print(result.is_safe)
        True
    """
    # Initialize Llama Stack client
    client = LlamaStackClient(base_url=base_url)

    # Get available shields if no default specified
    if default_shield_id is None:
        try:
            shields = client.shields.list()
            if shields:
                default_shield_id = shields[0].identifier
                print(f"Using default shield: {default_shield_id}")
            else:
                print("Warning: No safety shields available")
        except Exception as e:
            print(f"Warning: Could not fetch shields: {e}")

    # Create and return safety checker
    return LlamaStackSafetyChecker(client, default_shield_id)
