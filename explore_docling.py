#!/usr/bin/env python3
"""
Script to explore Docling library capabilities and parameters
"""

def explore_docling():
    try:
        from docling.document_converter import DocumentConverter
        
        print("OK Docling library is installed")
        print(f"\nDocumentConverter class: {DocumentConverter}")
        
        # Check available methods and attributes
        print(f"\nDocumentConverter methods: {dir(DocumentConverter)}")
        
        # Create an instance to explore
        converter = DocumentConverter()
        print(f"\nDocumentConverter instance: {converter}")
        print(f"Instance attributes: {dir(converter)}")
        
        # Check if there are any configuration parameters
        import inspect
        print(f"\nDocumentConverter signature: {inspect.signature(DocumentConverter)}")
        
        print("\n=== Checking docstring ===")
        print(inspect.getdoc(DocumentConverter))
        
    except ImportError as e:
        print(f"ERROR Import error: {e}")
        print("Please install Docling with: pip install docling")
        return
    except Exception as e:
        print(f"ERROR Error: {e}")
        import traceback
        print(traceback.format_exc())

def explore_document_methods():
    try:
        from docling.document_converter import DocumentConverter
        
        # Create a converter and get a sample document (using a simple PDF if available)
        converter = DocumentConverter()
        
        # Try to get a document object to explore
        try:
            # Create a simple test PDF in memory
            import io
            from reportlab.pdfgen import canvas
            
            # Create a minimal test PDF
            buffer = io.BytesIO()
            c = canvas.Canvas(buffer)
            c.drawString(100, 750, "Test Document")
            c.drawString(100, 730, "This is a test document for exploration.")
            c.save()
            buffer.seek(0)
            
            # Save temporarily
            with open("temp_test.pdf", "wb") as f:
                f.write(buffer.getvalue())
                
            # Convert the test document
            result = converter.convert("temp_test.pdf")
            doc = result.document
            
            print("\nOK Document object created successfully")
            print(f"\nDocument class: {type(doc)}")
            print(f"\nDocument methods: {dir(doc)}")
            
            # Check export methods
            print("\n=== Available Export Methods ===")
            for method in dir(doc):
                if method.startswith('export_to'):
                    print(f"- {method}")
            
            # Check document attributes
            print("\n=== Document Attributes ===")
            for attr in dir(doc):
                if not attr.startswith('__'):
                    try:
                        value = getattr(doc, attr)
                        if not callable(value):
                            print(f"- {attr}: {type(value)}")
                    except Exception:
                        pass
                        
            # Explore markdown export options
            if hasattr(doc, 'export_to_markdown'):
                import inspect
                print(f"\nexport_to_markdown signature: {inspect.signature(doc.export_to_markdown)}")
                print(f"export_to_markdown docstring: {inspect.getdoc(doc.export_to_markdown)}")
                
            # Explore json export options
            if hasattr(doc, 'export_to_dict'):
                import inspect
                print(f"\nexport_to_dict signature: {inspect.signature(doc.export_to_dict)}")
                print(f"export_to_dict docstring: {inspect.getdoc(doc.export_to_dict)}")
                
        except Exception as e:
            print(f"\nWARN Could not create test document: {e}")
            print("Skipping document object exploration")
            
        # Clean up
        import os
        if os.path.exists("temp_test.pdf"):
            try:
                os.remove("temp_test.pdf")
            except:
                pass
                
    except Exception as e:
        print(f"ERROR Error exploring document methods: {e}")
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    print("=== Exploring Docling Library ===")
    explore_docling()
    explore_document_methods()
    print("\n=== Exploration Complete ===")
