#!/usr/bin/env python3
"""
Script to create a very simple test document that requires minimal memory to process
"""

import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def create_simple_test_pdf():
    """Create a minimal test PDF document"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Add minimal content
    c.setFont("Helvetica", 12)
    c.drawString(100, 750, "Documento Simple de Prueba")
    c.drawString(100, 730, "Este es un documento muy simple para pruebas.")
    c.drawString(100, 710, "Contenido básico: texto plano sin imágenes.")
    
    c.save()
    buffer.seek(0)
    
    return buffer.getvalue()

def main():
    """Main function to create simple test document"""
    try:
        pdf_content = create_simple_test_pdf()
        
        # Save to file
        test_file_path = "test_simple_document.pdf"
        with open(test_file_path, "wb") as f:
            f.write(pdf_content)
            
        print("OK Documento simple creado:", test_file_path)
        
    except Exception as e:
        print("ERROR Error al crear el documento simple:", str(e))
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
