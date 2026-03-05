import sys
import subprocess

print("=== Checking Docling Installation ===")

try:
    # Check if docling is installed
    import docling
    print("OK Docling is installed")
    
    # Check if we can import DocumentConverter
    from docling.document_converter import DocumentConverter
    print("OK DocumentConverter is available")
    
    # Check if docling has any other modules or classes
    print("\n=== Docling Package Contents ===")
    print(dir(docling))
    
except ImportError as e:
    print(f"ERROR Import error: {e}")
    print("\nPlease install Docling with: pip install docling")
    print("\nOr install from GitHub: pip install git+https://github.com/docling-project/docling.git")

print("\n=== Checking Python Version ===")
print(f"Version: {sys.version}")
