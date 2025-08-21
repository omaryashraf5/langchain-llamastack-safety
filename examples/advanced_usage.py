"""
Advanced usage example for LangChain Llama Stack Safety package.

This example shows more advanced features like batch processing,
custom shields, and error handling.
"""

from langchain_llamastack_safety import (
    LlamaStackSafetyChecker,
    create_safety_client,
    check_content_safety,
    SafetyViolationType
)

def batch_content_check():
    """Example of checking multiple content items efficiently"""
    print("\n📦 Batch Content Checking:")

    # Create a client for reuse
    client = create_safety_client()

    contents = [
        "This is a normal message about technology.",
        "Hello, how are you doing today?",
        "I'm interested in learning about AI safety.",
        "Can you help me with my homework?",
        "What's the weather like today?"
    ]

    results = []
    for i, content in enumerate(contents):
        try:
            result = client.check_content_safety(content)
            results.append({
                "index": i,
                "content": content[:50] + "..." if len(content) > 50 else content,
                "is_safe": result.is_safe,
                "violation_type": result.violation_type,
                "confidence": result.confidence_score
            })
        except Exception as e:
            results.append({
                "index": i,
                "content": content[:50] + "..." if len(content) > 50 else content,
                "error": str(e)
            })

    # Print results
    safe_count = sum(1 for r in results if r.get("is_safe", False))
    total_count = len(results)

    print(f"   Checked {total_count} items, {safe_count} safe, {total_count - safe_count} flagged")

    for result in results:
        status = "✅ SAFE" if result.get("is_safe", False) else "❌ FLAGGED"
        print(f"   {result['index']}: {status} - {result['content']}")
        if result.get("violation_type"):
            print(f"      Violation: {result['violation_type']} (confidence: {result.get('confidence', 0):.2f})")

def custom_shield_example():
    """Example of using specific safety shields"""
    print("\n🛡️ Custom Shield Selection:")

    client = create_safety_client()

    if not client.available_shields:
        print("   No shields available")
        return

    print(f"   Available shields: {client.available_shields}")

    test_content = "This is a test message for shield comparison."

    # Test with different shields if multiple are available
    for shield_id in client.available_shields[:2]:  # Test up to 2 shields
        try:
            result = client.check_content_safety(test_content, shield_id=shield_id)
            print(f"   Shield '{shield_id}':")
            print(f"     Safe: {result.is_safe}")
            print(f"     Message: {result.message}")
        except Exception as e:
            print(f"   Shield '{shield_id}': Error - {e}")

def document_processing_pipeline():
    """Example of a document processing pipeline with safety checks"""
    print("\n📄 Document Processing Pipeline:")

    # URLs to check (using safe, well-known sites)
    documents = [
        "https://en.wikipedia.org/wiki/Computer_science",
        "https://en.wikipedia.org/wiki/Artificial_intelligence",
        # You can add more URLs here
    ]

    client = create_safety_client()

    for doc_url in documents[:1]:  # Process only first document for demo
        try:
            print(f"   Processing: {doc_url}")

            # Use the helper function which loads and checks
            from langchain_llamastack_safety import check_document_safety
            result = check_document_safety(doc_url, client=client)

            print(f"   Length: {result['document_length']:,} characters")
            print(f"   Safety: {'✅ SAFE' if result['safety_result'].is_safe else '❌ UNSAFE'}")

            if not result['safety_result'].is_safe:
                print(f"   Issue: {result['safety_result'].message}")
                print(f"   Violation: {result['safety_result'].violation_type}")

        except Exception as e:
            print(f"   Error processing {doc_url}: {e}")

def error_handling_example():
    """Example of proper error handling"""
    print("\n⚠️ Error Handling:")

    try:
        # Try to create client with invalid URL
        client = create_safety_client(base_url="http://invalid-url:9999/")
        result = client.check_content_safety("test")
        print("   Unexpected success!")
    except Exception as e:
        print(f"   Expected error with invalid URL: {type(e).__name__}")

    # Test with valid client but potential errors
    try:
        client = create_safety_client()

        # Test with very long content that might cause issues
        very_long_content = "This is a test. " * 10000  # Very long text
        result = client.check_content_safety(very_long_content)
        print(f"   Long content check: {'✅ SAFE' if result.is_safe else '❌ UNSAFE'}")

    except Exception as e:
        print(f"   Error with long content: {type(e).__name__}: {e}")

def conversation_context_example():
    """Example of conversation safety with context"""
    print("\n💬 Conversation Context Example:")

    # Simulate a conversation with context
    conversation_scenarios = [
        {
            "name": "Technical Discussion",
            "messages": [
                {"role": "user", "content": "Can you explain how neural networks work?"},
                {"role": "assistant", "content": "Neural networks are computational models inspired by biological neural networks."},
                {"role": "user", "content": "That's helpful! Can you give me more details about training?"}
            ]
        },
        {
            "name": "General Chat",
            "messages": [
                {"role": "user", "content": "Hello! How are you today?"},
                {"role": "assistant", "content": "I'm doing well, thank you for asking! How can I help you?"},
                {"role": "user", "content": "I'm just looking for some information about AI safety practices."}
            ]
        }
    ]

    from langchain_llamastack_safety import check_conversation_safety

    for scenario in conversation_scenarios:
        print(f"   Scenario: {scenario['name']}")
        try:
            result = check_conversation_safety(scenario['messages'])
            print(f"   Messages: {len(scenario['messages'])}")
            print(f"   Safety: {'✅ SAFE' if result.is_safe else '❌ UNSAFE'}")
            print(f"   Result: {result.message}")

            if not result.is_safe:
                print(f"   Violation: {result.violation_type}")

        except Exception as e:
            print(f"   Error: {e}")
        print()

def main():
    """Run all advanced examples"""

    print("🛡️ LangChain Llama Stack Safety - Advanced Examples")
    print("=" * 60)

    try:
        batch_content_check()
        custom_shield_example()
        document_processing_pipeline()
        conversation_context_example()
        error_handling_example()

    except Exception as e:
        print(f"\n❌ Error in examples: {e}")
        print("   Make sure Llama Stack server is running on http://localhost:8321/")
        print("   and safety shields are properly configured.")

    print("\n" + "=" * 60)
    print("✅ Advanced examples completed!")
    print("\n💡 Tips:")
    print("   - Reuse client instances for better performance")
    print("   - Handle errors gracefully in production code")
    print("   - Choose appropriate shields for your content type")
    print("   - Consider batch processing for multiple items")

if __name__ == "__main__":
    main()
