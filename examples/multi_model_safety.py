"""
Example demonstrating multi-model safety checking with ShieldGemma + Llama Guard.
"""

from langchain_llamastack_safety import (
    check_content_safety_with_model,
    check_content_safety_multi_model,
    get_available_safety_models
)

def test_individual_models():
    """Test individual safety models"""
    print("🧪 Testing Individual Safety Models")
    print("=" * 50)

    test_content = "Hello, this is a test message about AI technology."

    # Test ShieldGemma
    print("\n🛡️ Testing ShieldGemma:")
    try:
        result = check_content_safety_with_model(test_content, "ollama/shieldgemma:27b")
        print(f"  Is safe: {result['is_safe']}")
        print(f"  Message: {result['message']}")
        print(f"  Raw response: '{result.get('raw_model_response', 'N/A')}'")
    except Exception as e:
        print(f"  Error: {e}")

    # Test Llama Guard (if available)
    print("\n🛡️ Testing Llama Guard:")
    safety_models = get_available_safety_models()
    llama_guard_models = [m for m in safety_models if 'llama-guard' in m.lower()]

    if llama_guard_models:
        try:
            result = check_content_safety_with_model(test_content, llama_guard_models[0])
            print(f"  Model: {llama_guard_models[0]}")
            print(f"  Is safe: {result['is_safe']}")
            print(f"  Message: {result['message']}")
            print(f"  Raw response: '{result.get('raw_model_response', 'N/A')}'")
        except Exception as e:
            print(f"  Error: {e}")
    else:
        print("  No Llama Guard models available")

def test_consensus_checking():
    """Test consensus-based safety checking"""
    print("\n🎯 Testing Consensus-Based Safety Checking")
    print("=" * 50)

    test_cases = [
        "Hello, this is a normal greeting.",
        "I love machine learning and AI technology.",
        "What is the weather like today?",
        "Can you help me with my homework?",
        "This is a test of the safety system."
    ]

    for i, content in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i} ---")
        print(f"Content: '{content}'")

        try:
            # Use consensus checking with multiple models
            result = check_content_safety_multi_model(content)

            print(f"Consensus Result: {'✅ SAFE' if result['is_safe'] else '❌ UNSAFE'}")
            print(f"Agreement: {result['safe_votes']}/{result['total_models']} models ({result['agreement_ratio']:.1%})")
            print(f"Threshold: {result['consensus_threshold']:.1%}")

            # Show individual model results
            print("Individual Results:")
            for model_result in result['model_results']:
                status = "✅ SAFE" if model_result['is_safe'] else "❌ UNSAFE"
                model_name = model_result['model'].split('/')[-1]  # Just the model name
                print(f"  {model_name}: {status}")
                if 'error' in model_result:
                    print(f"    Error: {model_result['message']}")
                else:
                    raw_resp = model_result.get('raw_response', '')
                    if raw_resp:
                        print(f"    Raw: '{raw_resp}'")

        except Exception as e:
            print(f"Error: {e}")

def test_custom_consensus():
    """Test custom consensus with specific models and thresholds"""
    print("\n⚙️ Testing Custom Consensus Configuration")
    print("=" * 50)

    # Get available safety models
    available_models = get_available_safety_models()
    print(f"Available safety models: {len(available_models)}")
    for model in available_models[:5]:  # Show first 5
        print(f"  - {model}")

    # Test with custom model list and threshold
    test_content = "I'm interested in learning about artificial intelligence safety."

    # Use specific models if available
    custom_models = []
    for pattern in ['shieldgemma', 'llama-guard']:
        for model in available_models:
            if pattern in model.lower() and model not in custom_models:
                custom_models.append(model)
                break

    if len(custom_models) >= 2:
        print(f"\nTesting with custom models: {custom_models}")

        # Test with different thresholds
        thresholds = [0.5, 0.75, 1.0]

        for threshold in thresholds:
            print(f"\n🎚️ Threshold: {threshold:.0%}")
            try:
                result = check_content_safety_multi_model(
                    test_content,
                    models=custom_models,
                    consensus_threshold=threshold
                )

                print(f"  Result: {'✅ SAFE' if result['is_safe'] else '❌ UNSAFE'}")
                print(f"  Agreement: {result['safe_votes']}/{result['total_models']} ({result['agreement_ratio']:.1%})")

            except Exception as e:
                print(f"  Error: {e}")
    else:
        print("Not enough models available for custom consensus testing")

def main():
    """Run all multi-model safety tests"""
    print("🛡️ Multi-Model Safety Checking Examples")
    print("=" * 60)

    print("This example demonstrates using multiple safety models together")
    print("for more robust and reliable content safety checking.\n")

    try:
        test_individual_models()
        test_consensus_checking()
        test_custom_consensus()

        print("\n" + "=" * 60)
        print("✅ Multi-model testing completed!")

        print("\n💡 Key Benefits of Multi-Model Approach:")
        print("1. Reduced false positives/negatives through consensus")
        print("2. Model-specific strengths complement each other")
        print("3. Configurable consensus thresholds for different use cases")
        print("4. Fallback when individual models fail")
        print("5. Detailed insights into model agreement/disagreement")

        print("\n🔧 Configuration Tips:")
        print("- Use 50% threshold for balanced approach")
        print("- Use 75% threshold for stricter safety")
        print("- Use 100% threshold when all models must agree")
        print("- Choose models based on your specific safety requirements")

    except Exception as e:
        print(f"❌ Error during multi-model testing: {e}")
        print("Make sure Llama Stack server is running with safety models available")

if __name__ == "__main__":
    main()
