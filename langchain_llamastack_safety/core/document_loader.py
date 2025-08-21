"""
Document loading functionality for various content types.
"""

import os
import re
import html
import requests
from bs4 import BeautifulSoup
from readability import Document as ReadabilityDocument
from markdownify import markdownify
from langchain_community.document_loaders import PyPDFLoader
import tempfile


def load_document(source: str) -> str:
    """
    Load document content from URL or file.

    Args:
        source: URL, file path, or plain text content

    Returns:
        str: Extracted document content
    """
    is_url = source.startswith(('http://', 'https://'))
    is_pdf = source.lower().endswith('.pdf')

    if is_pdf:
        return load_pdf(source, is_url=is_url)
    elif is_url:
        return load_from_url(source)
    else:
        # Treat as plain text content
        return source


def load_pdf(source: str, is_url: bool = False) -> str:
    """
    Load PDF content from file path or URL.

    Args:
        source: PDF file path or URL
        is_url: Whether source is a URL

    Returns:
        str: Extracted PDF text content
    """
    if is_url:
        response = requests.get(source)
        response.raise_for_status()
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(response.content)
            file_path = temp_file.name
    else:
        file_path = source

    try:
        loader = PyPDFLoader(file_path)
        docs = loader.load()
        return "\n\n".join([doc.page_content for doc in docs])
    finally:
        if is_url:
            os.remove(file_path)


def load_from_url(url: str) -> str:
    """
    Load content from web URL using readability extraction.

    Args:
        url: Web page URL

    Returns:
        str: Extracted and cleaned text content
    """
    headers = {'User-Agent': 'Mozilla/5.0 (compatible; SafetyChecker/1.0)'}
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()

    # Extract main content using readability
    doc = ReadabilityDocument(response.text)
    html_main = doc.summary(html_partial=True)
    soup = BeautifulSoup(html_main, "html.parser")

    # Remove unwanted elements
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav", "aside"]):
        tag.decompose()

    # Convert to markdown and clean up
    md_text = markdownify(str(soup), heading_style="ATX")
    md_text = html.unescape(md_text)
    md_text = re.sub(r"\n{3,}", "\n\n", md_text).strip()

    return md_text
