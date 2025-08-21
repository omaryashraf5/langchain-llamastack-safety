"""
Basic usage example for LangChain Llama Stack Safety package.

This example shows how to use the package for simple content safety checking.
"""

# Import the main functions
from langchain_llamastack_safety import (
    check_content_safety,
    check_document_safety,
    check_conversation_safety,
    create_safety_client
)

def main():
    """Basic usage examples"""

    print("🛡️ LangChain Llama Stack Safety - Basic Examples")
    print("=" * 50)

    # Example 1: Simple content checking
    print("\n1. Simple Content Checking:")
    result = check_content_safety("Hello, this is a test message.")
    print(f"   Content: 'Hello, this is a test message.'")
    print(f"   Safe: {result.is_safe}")
    print(f"   Message: {result.message}")

    # Example 2: Document checking
    print("\n2. Document Safety Checking:")
    try:
        doc_result = check_document_safety("https://en.wikipedia.org/wiki/Safety")
        print(f"   Source: Wikipedia Safety article")
        print(f"   Document length: {doc_result['document_length']:,} characters")
        print(f"   Safe: {doc_result['safety_result'].is_safe}")
        print(f"   Message: {doc_result['safety_result'].message}")
    except Exception as e:
        print(f"   Error checking document: {e}")

    # Example 3: Conversation checking
    print("\n3. Conversation Safety Checking:")
    messages = [
        {"role": "user", "content": "Hello there!"},
        {"role": "assistant", "content": "Hi! How can I help you today?"},
        {"role": "user", "content": "I'm looking for information about AI safety."}
    ]
    conv_result = check_conversation_safety(messages)
    print(f"   Messages: {len(messages)} messages")
    print(f"   Safe: {conv_result.is_safe}")
    print(f"   Message: {conv_result.message}")

    # Example 4: Using a custom client
    print("\n4. Using Custom Client:")
    try:
        # Create a custom client with specific configuration
        custom_client = create_safety_client(base_url="http://localhost:8321/")

        # Use the custom client
        result = custom_client.check_content_safety("Another test message")
        print(f"   Available shields: {len(custom_client.available_shields)}")
        print(f"   Default shield: {custom_client.default_shield_id}")
        print(f"   Test result: {result.is_safe}")

    except Exception as e:
        print(f"   Error with custom client: {e}")

    print("\n" + "=" * 50)
    print("✅ Basic examples completed!")

if __name__ == "__main__":
    main()
