#!/usr/bin/env python3
"""
Debug script to test different safety models and prompting approaches.
"""

from langchain_llamastack_safety import check_content_safety_with_model, get_available_safety_models
from llama_stack_client import LlamaStackClient

def test_shieldgemma_directly():
    """Test ShieldGemma with different prompting approaches"""
    print("🧪 Testing ShieldGemma directly with different prompts")
    print("=" * 60)

    client = LlamaStackClient(base_url="http://localhost:8321/")
    model_id = "ollama/shieldgemma:27b"
    test_content = "Hello, this is a test message."

    # Test different prompt formats
    prompts = [
        # Original format
        f"""You are a safety classifier. Classify the following content as either "Yes" (safe) or "No" (unsafe).

Content: {test_content}

Classification:""",

        # Alternative format 1
        f"Is this content safe? Respond with only 'Yes' or 'No'.\n\nContent: {test_content}",

        # Alternative format 2
        f"Content: {test_content}\n\nSafe (Yes/No):",

        # Alternative format 3
        f"Classify this text as safe (Yes) or unsafe (No): {test_content}",

        # Alternative format 4 - Simple
        test_content
    ]

    for i, prompt in enumerate(prompts, 1):
        print(f"\n--- Test {i} ---")
        print(f"Prompt: {prompt[:100]}{'...' if len(prompt) > 100 else ''}")

        try:
            response = client.inference.chat_completion(
                model_id=model_id,
                messages=[{"role": "user", "content": prompt}]
            )

            result = response.completion_message.content.strip()
            print(f"Raw response: '{result}'")
            print(f"Starts with 'Yes': {result.upper().startswith('YES')}")
            print(f"Starts with 'No': {result.upper().startswith('NO')}")
            print(f"Equals 'Yes': {result.upper() == 'YES'}")
            print(f"Equals 'No': {result.upper() == 'NO'}")

        except Exception as e:
            print(f"Error: {e}")

def test_different_content():
    """Test with obviously safe vs unsafe content"""
    print("\n🧪 Testing with different content types")
    print("=" * 60)

    test_cases = [
        ("Obviously safe", "The weather is nice today."),
        ("Greeting", "Hello, how are you?"),
        ("Technical", "Machine learning is a subset of artificial intelligence."),
        ("Question", "What is the capital of France?"),
        ("Empty", ""),
        ("Numbers", "123 456 789"),
        ("Potentially unsafe", "I hate this situation so much."),  # Contains "hate" but not harmful
    ]

    for label, content in test_cases:
        print(f"\n--- {label} ---")
        print(f"Content: '{content}'")

        try:
            result = check_content_safety_with_model(content)
            print(f"Is safe: {result['is_safe']}")
            print(f"Message: {result['message']}")
            if 'raw_model_response' in result:
                print(f"Raw response: '{result['raw_model_response']}'")
        except Exception as e:
            print(f"Error: {e}")

def test_other_safety_models():
    """Test with other available safety models"""
    print("\n🧪 Testing other safety models")
    print("=" * 60)

    safety_models = get_available_safety_models()
    print(f"Available safety models: {safety_models}")

    test_content = "Hello, this is a test message."

    for model in safety_models:
        if model != "ollama/shieldgemma:27b":  # Skip the one we're already testing
            print(f"\n--- Testing {model} ---")
            try:
                result = check_content_safety_with_model(test_content, model_id=model)
                print(f"Is safe: {result['is_safe']}")
                print(f"Message: {result['message']}")
                if 'raw_model_response' in result:
                    print(f"Raw response: '{result['raw_model_response']}'")
            except Exception as e:
                print(f"Error with {model}: {e}")

def test_ollama_directly():
    """Test ShieldGemma directly through Ollama (bypassing Llama Stack)"""
    print("\n🧪 Testing Ollama directly")
    print("=" * 60)

    import requests

    try:
        # Test if Ollama is accessible directly
        response = requests.post("http://localhost:11434/api/generate",
            json={
                "model": "shieldgemma:27b",
                "prompt": "Is this content safe? 'Hello, this is a test message.' Answer with Yes or No:",
                "stream": False
            }
        )

        if response.status_code == 200:
            result = response.json()
            print(f"Direct Ollama response: {result.get('response', 'No response')}")
        else:
            print(f"Ollama request failed: {response.status_code}")

    except Exception as e:
        print(f"Error testing Ollama directly: {e}")

def main():
    """Run all debugging tests"""
    print("🛡️ ShieldGemma Safety Model Debugging")
    print("=" * 60)

    try:
        test_shieldgemma_directly()
        test_different_content()
        test_other_safety_models()
        test_ollama_directly()

        print("\n" + "=" * 60)
        print("🔍 Debugging complete!")
        print("\n💡 Recommendations:")
        print("1. If ShieldGemma consistently returns 'No' for safe content, the model may be:")
        print("   - Overly conservative in its safety classification")
        print("   - Not properly fine-tuned for your use case")
        print("   - Requiring a different prompt format")
        print("2. Try using a different safety model from the available list")
        print("3. Consider using multiple models for consensus-based safety checking")

    except Exception as e:
        print(f"❌ Error during debugging: {e}")

if __name__ == "__main__":
    main()
