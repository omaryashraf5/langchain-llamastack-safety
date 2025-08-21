"""
Setup configuration for LangChain Llama Stack Safety package.
"""

from setuptools import setup, find_packages

# Read requirements from file
def read_requirements():
    """Read requirements from requirements.txt"""
    try:
        with open('requirements.txt', 'r') as f:
            return [line.strip() for line in f if line.strip() and not line.startswith('#')]
    except FileNotFoundError:
        return [
            'llama-stack-client>=0.1.0',
            'langchain>=0.1.0',
            'langchain-core>=0.1.0',
            'langchain-community>=0.1.0',
            'beautifulsoup4>=4.9.0',
            'markdownify>=0.11.0',
            'readability-lxml>=0.8.0',
            'requests>=2.25.0',
            'ray[serve]>=2.0.0',
            'starlette>=0.20.0'
        ]

# Read long description from README
def read_long_description():
    """Read long description from README.md"""
    try:
        with open('README.md', 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return "AI-powered content safety checking using LangChain and Llama Stack"

setup(
    name="langchain-llamastack-safety",
    version="0.1.0",
    author="LangChain Llama Stack Safety Team",
    author_email="",
    description="AI-powered content safety checking using LangChain and Llama Stack",
    long_description=read_long_description(),
    long_description_content_type="text/markdown",
    url="",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: Filters",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-asyncio>=0.21.0",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.991",
        ],
        "api": [
            "ray[serve]>=2.0.0",
            "starlette>=0.20.0",
            "uvicorn>=0.18.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "langchain-safety-cli=langchain_llamastack_safety.cli:main",
        ],
    },
    package_data={
        "langchain_llamastack_safety": ["*.md", "*.txt"],
    },
    include_package_data=True,
    zip_safe=False,
)
