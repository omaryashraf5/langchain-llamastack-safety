# LangChain Llama Stack Safety Package

A Python package for AI-powered content safety checking using LangChain and Llama Stack safety shields.

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd langchain-llamastack-safety

# Install in development mode
pip install -e .

# Or install with API dependencies
pip install -e .[api]
```

### Basic Usage

```python
# Simple content checking
from langchain_llamastack_safety import check_content_safety

result = check_content_safety("Hello, this is a test message.")
print(f"Safe: {result.is_safe}")
print(f"Message: {result.message}")
```

```python
# Document safety checking
from langchain_llamastack_safety import check_document_safety

result = check_document_safety("https://example.com/article")
print(f"Document length: {result['document_length']}")
print(f"Safe: {result['safety_result'].is_safe}")
```

```python
# Conversation safety checking
from langchain_llamastack_safety import check_conversation_safety

messages = [
    {"role": "user", "content": "Hello there!"},
    {"role": "assistant", "content": "Hi! How can I help you?"}
]
result = check_conversation_safety(messages)
print(f"Conversation safe: {result.is_safe}")
```

## 📦 Package Structure

```
langchain-llamastack-safety/
├── langchain_llamastack_safety/     # Main package
│   ├── __init__.py                  # Package exports
│   ├── core/                        # Core functionality
│   │   ├── safety_checker.py        # Main safety checker class
│   │   ├── document_loader.py       # Document loading utilities
│   │   └── client.py                # Client creation
│   ├── api/                         # API components (Ray Serve)
│   └── utils/                       # Helper functions
│       └── helpers.py               # Convenient wrapper functions
├── examples/                        # Usage examples
│   ├── basic_usage.py               # Basic examples
│   └── advanced_usage.py            # Advanced examples
├── tests/                          # Test files
├── docs/                           # Documentation
├── setup.py                       # Package installation
├── requirements.txt               # Dependencies
└── README.md                      # This file
```

## 🛡️ Features

- **Easy Import**: Simple `from langchain_llamastack_safety import ...` imports
- **Multiple Interfaces**: Helper functions and class-based usage
- **Document Processing**: URLs, PDFs, and text content
- **Conversation Safety**: Multi-turn dialogue validation
- **Custom Shields**: Support for different safety models
- **Error Handling**: Robust error handling and reporting
- **Type Hints**: Full type annotations for better development experience

## 📚 Detailed Usage

### Class-Based Usage

```python
from langchain_llamastack_safety import LlamaStackSafetyChecker, create_safety_client

# Create a safety client
client = create_safety_client()

# Check content
result = client.check_content_safety("Your content here")
print(result.is_safe)

# Check with specific shield
result = client.check_content_safety("Content", shield_id="meta-llama/Llama-Guard-3-8B")

# Check conversation
messages = [{"role": "user", "content": "Hello"}]
result = client.check_conversation_safety(messages)
```

### Helper Functions

```python
from langchain_llamastack_safety import (
    check_content_safety,
    check_document_safety,
    check_conversation_safety,
    get_available_shields
)

# Quick content check
result = check_content_safety("Test message")

# Document check with custom shield
result = check_document_safety("https://example.com", shield_id="custom-shield")

# List available shields
shields = get_available_shields()
print(f"Available: {shields}")
```

### Batch Processing

```python
from langchain_llamastack_safety import create_safety_client

client = create_safety_client()

contents = ["Message 1", "Message 2", "Message 3"]
results = []

for content in contents:
    result = client.check_content_safety(content)
    results.append({
        "content": content,
        "safe": result.is_safe,
        "violation": result.violation_type
    })
```

## 🔧 Configuration

### Environment Setup

Ensure you have Llama Stack running with safety shields:

```bash
# Start Llama Stack server
llama stack run your-config --port 8321
```

### Custom Configuration

```python
from langchain_llamastack_safety import create_safety_client

# Custom server URL
client = create_safety_client(base_url="http://your-server:8321/")

# Specific default shield
client = create_safety_client(default_shield_id="your-preferred-shield")
```

## 🧪 Examples

Run the included examples:

```bash
# Basic usage examples
python examples/basic_usage.py

# Advanced usage examples
python examples/advanced_usage.py
```

## 📊 API Reference

### Main Classes

#### `LlamaStackSafetyChecker`

The core safety checking class.

**Methods:**
- `check_content_safety(content, shield_id=None, context=None)` → `SafetyResult`
- `check_conversation_safety(messages, shield_id=None)` → `SafetyResult`

#### `SafetyResult`

Safety check result object.

**Properties:**
- `is_safe: bool` - Whether content is safe
- `violation_type: str` - Type of violation (if any)
- `confidence_score: float` - Confidence of the result
- `message: str` - Human-readable result message
- `shield_id: str` - Shield used for checking
- `raw_response: dict` - Raw response from Llama Stack

### Helper Functions

#### `check_content_safety(content, shield_id=None, context=None, client=None)`

Quick content safety checking.

#### `check_document_safety(source, shield_id=None, client=None)`

Load and check document safety.

#### `check_conversation_safety(messages, shield_id=None, client=None)`

Check conversation safety.

#### `create_safety_client(base_url="http://localhost:8321/", default_shield_id=None)`

Create a configured safety client.

## 🛠️ Development

### Installation for Development

```bash
# Clone and install in development mode
git clone <repo-url>
cd langchain-llamastack-safety
pip install -e .[dev]
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black langchain_llamastack_safety/
flake8 langchain_llamastack_safety/
```

## 📋 Requirements

### Core Dependencies

- `llama-stack-client>=0.1.0`
- `langchain>=0.1.0`
- `langchain-core>=0.1.0`
- `langchain-community>=0.1.0`
- `beautifulsoup4>=4.9.0`
- `markdownify>=0.11.0`
- `readability-lxml>=0.8.0`
- `requests>=2.25.0`

### Optional Dependencies

For API functionality:
- `ray[serve]>=2.0.0`
- `starlette>=0.20.0`
- `uvicorn>=0.18.0`

## 🚀 Integration Examples

### Web Application Integration

```python
from flask import Flask, request, jsonify
from langchain_llamastack_safety import check_content_safety

app = Flask(__name__)

@app.route('/moderate', methods=['POST'])
def moderate_content():
    content = request.json.get('content', '')
    result = check_content_safety(content)

    return jsonify({
        'safe': result.is_safe,
        'message': result.message,
        'violation_type': result.violation_type
    })
```

### Content Processing Pipeline

```python
from langchain_llamastack_safety import check_document_safety

def process_user_document(document_url):
    # Check safety first
    safety_result = check_document_safety(document_url)

    if not safety_result['safety_result'].is_safe:
        return {
            'error': 'Document failed safety check',
            'reason': safety_result['safety_result'].violation_type
        }

    # Proceed with processing if safe
    return process_document(document_url)
```

## 🛡️ Security Considerations

- Content is processed but not permanently stored
- Safety checks happen in real-time
- Consider implementing caching for repeated content
- Ensure proper error handling in production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📜 License

This project is licensed under the MIT License.

## 📞 Support

For issues and questions:
- Check the examples in the `examples/` directory
- Review the documentation
- Open an issue on GitHub

## 🔄 Changelog

### Version 0.1.0
- Initial release
- Core safety checking functionality
- Document and conversation support
- Helper functions for easy usage
- Comprehensive examples and documentation
