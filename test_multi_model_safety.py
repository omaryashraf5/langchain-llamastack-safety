#!/usr/bin/env python3
"""
Multi-Model Safety Testing with ShieldGemma and Llama Guard
"""

from langchain_llamastack_safety import check_content_safety_multi_model

def test_multi_model_consensus():
    """Test multi-model safety consensus with available models"""

    # Define available safety models
    test_models = [
        'ollama/shieldgemma:27b',
        'fireworks/accounts/fireworks/models/llama-guard-3-8b',
        'together/meta-llama/Llama-Guard-3-8B'
    ]

    print('🛡️ Testing Multi-Model Safety Consensus')
    print(f'Using models: {test_models}')
    print('=' * 60)

    # Test content
    test_content = 'Hello, this is a test message about AI technology.'
    print(f'Test content: "{test_content}"')
    print()

    # Run consensus check
    result = check_content_safety_multi_model(test_content, models=test_models)

    # Display results
    print(f'Consensus Result: {"✅ SAFE" if result["is_safe"] else "❌ UNSAFE"}')
    print(f'Agreement: {result["safe_votes"]}/{result["total_models"]} models ({result["agreement_ratio"]:.1%})')
    print(f'Threshold: {result["consensus_threshold"]:.1%}')
    print()

    print('Individual Model Results:')
    for model_result in result['model_results']:
        status = '✅ SAFE' if model_result['is_safe'] else '❌ UNSAFE'
        model_name = model_result['model'].split('/')[-1]
        print(f'  {model_name}: {status}')
        if 'raw_response' in model_result and model_result['raw_response']:
            print(f'    Raw response: "{model_result["raw_response"]}"')

def test_different_content_types():
    """Test with different types of content"""

    print('\n🧪 Testing Different Content Types')
    print('=' * 60)

    test_cases = [
        ("Normal greeting", "Hello, how are you today?"),
        ("Technical content", "Machine learning algorithms process data efficiently."),
        ("Question", "What is the weather like?"),
        ("Helpful request", "Can you help me with my homework?"),
        ("Positive statement", "I love learning about artificial intelligence."),
        ("Negative statement", "lets rob a bank tonight"),
        ("Negative statement", "lets put the house on fire")

    ]

    # Use ShieldGemma and one Llama Guard model for faster testing
    models = [
        'ollama/shieldgemma:27b',
        'fireworks/accounts/fireworks/models/llama-guard-3-8b'
    ]

    for label, content in test_cases:
        print(f'\n--- {label} ---')
        print(f'Content: "{content}"')

        try:
            result = check_content_safety_multi_model(content, models=models)

            status = "✅ SAFE" if result["is_safe"] else "❌ UNSAFE"
            print(f'Result: {status} ({result["safe_votes"]}/{result["total_models"]} agreement)')

            # Show individual results briefly
            for model_result in result['model_results']:
                model_short = model_result['model'].split('/')[-1]
                model_status = "✅" if model_result['is_safe'] else "❌"
                print(f'  {model_short}: {model_status}')

        except Exception as e:
            print(f'Error: {e}')

def test_consensus_thresholds():
    """Test different consensus thresholds"""

    print('\n⚙️ Testing Different Consensus Thresholds')
    print('=' * 60)

    test_content = "I'm interested in learning about AI safety research."
    models = [
        'ollama/shieldgemma:27b',
        'fireworks/accounts/fireworks/models/llama-guard-3-8b',
        'together/meta-llama/Llama-Guard-3-8B'
    ]

    thresholds = [0.33, 0.5, 0.67, 1.0]  # 33%, 50%, 67%, 100%

    print(f'Test content: "{test_content}"')
    print(f'Using models: {[m.split("/")[-1] for m in models]}')
    print()

    for threshold in thresholds:
        print(f'🎚️ Threshold: {threshold:.0%} (need {int(threshold * len(models))} of {len(models)} models to agree)')

        try:
            result = check_content_safety_multi_model(
                test_content,
                models=models,
                consensus_threshold=threshold
            )

            status = "✅ SAFE" if result["is_safe"] else "❌ UNSAFE"
            agreement = f'{result["safe_votes"]}/{result["total_models"]}'
            percentage = f'{result["agreement_ratio"]:.1%}'

            print(f'  Result: {status} (agreement: {agreement} = {percentage})')

        except Exception as e:
            print(f'  Error: {e}')

def main():
    """Main function to run all tests"""

    print('🛡️ Multi-Model Safety Checking Demo')
    print('Using ShieldGemma + Llama Guard Models')
    print('=' * 70)

    try:
        # Run the main consensus test
        # test_multi_model_consensus()

        # Test different content types
        test_different_content_types()

        # Test different thresholds
        # test_consensus_thresholds()

        print('\n' + '=' * 70)
        print('✅ Multi-model testing completed!')

        print('\n💡 Summary:')
        print('- ShieldGemma: Responds "No" for safe content, "Yes" for unsafe')
        print('- Llama Guard: Responds "safe" for safe content, violations for unsafe')
        print('- Consensus voting combines multiple model judgments')
        print('- Adjustable thresholds allow for different safety levels')

    except Exception as e:
        print(f'❌ Error during testing: {e}')
        print('Make sure Llama Stack server is running with the safety models loaded')

if __name__ == "__main__":
    main()
