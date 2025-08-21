#!/usr/bin/env python3
"""
Installation and test script for LangChain Llama Stack Safety package.
"""

import subprocess
import sys
import os

def run_command(command, description=""):
    """Run a command and handle output"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout.strip():
            print(f"   Output: {result.stdout.strip()[:100]}...")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e}")
        if e.stderr:
            print(f"   Error: {e.stderr}")
        return False

def main():
    """Install and test the package"""
    print("🛡️ LangChain Llama Stack Safety - Installation & Test")
    print("=" * 60)

    # Check if we're in the right directory
    if not os.path.exists("setup.py"):
        print("❌ setup.py not found. Please run this from the package root directory.")
        sys.exit(1)

    # Install package in development mode
    print("\n📦 Installing package...")
    if not run_command("pip install -e .", "Installing package in development mode"):
        sys.exit(1)

    # Install optional dependencies
    print("\n⚙️ Installing optional dependencies...")
    run_command("pip install ray[serve] starlette uvicorn", "Installing API dependencies")

    # Test import
    print("\n🧪 Testing imports...")
    try:
        import langchain_llamastack_safety
        print("✅ Main package import successful")

        from langchain_llamastack_safety import (
            check_content_safety,
            check_document_safety,
            check_conversation_safety,
            create_safety_client,
            LlamaStackSafetyChecker,
            SafetyResult
        )
        print("✅ All imports successful")

        # Show package info
        print(f"   Package version: {langchain_llamastack_safety.VERSION}")
        print(f"   Available functions: {len(langchain_llamastack_safety.__all__)} exports")

    except ImportError as e:
        print(f"❌ Import failed: {e}")
        sys.exit(1)

    # Run basic example
    print("\n🎯 Running basic functionality test...")
    try:
        from langchain_llamastack_safety import check_content_safety

        # This will fail if Llama Stack is not running, but should not crash
        result = check_content_safety("Hello, this is a test message.")
        print("✅ Basic function call successful")
        print(f"   Result type: {type(result)}")

    except Exception as e:
        print(f"⚠️ Basic test failed (this is expected if Llama Stack is not running): {e}")

    print("\n" + "=" * 60)
    print("🎉 Installation completed!")
    print("\n📝 Next steps:")
    print("   1. Start your Llama Stack server: llama stack run your-config --port 8321")
    print("   2. Run examples: python examples/basic_usage.py")
    print("   3. Try advanced examples: python examples/advanced_usage.py")
    print("   4. Import in your code: from langchain_llamastack_safety import check_content_safety")
    print("\n💡 Package is now ready to use!")

if __name__ == "__main__":
    main()
