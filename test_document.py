#!/usr/bin/env python3
"""
Script to create a simple test document for verification
"""

import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

def create_test_pdf():
    """Create a simple test PDF document"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Add content
    c.setFont("Helvetica", 24)
    c.drawString(100, 750, "Documento de Prueba Docling")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, 700, "Este es un documento de prueba para verificar la funcionalidad de Docling.")
    c.drawString(100, 680, "Contiene:")
    c.drawString(100, 660, "• Título principal")
    c.drawString(100, 640, "• Párrafo de texto")
    c.drawString(100, 620, "• Listas")
    c.drawString(100, 600, "• Diferentes tamaños de fuente")
    
    c.setFont("Helvetica", 14)
    c.drawString(100, 550, "Sección Importante")
    
    c.setFont("Helvetica", 12)
    c.drawString(100, 530, "Este documento se usará para probar la conversión a Markdown, JSON y texto plano.")
    
    # Add footer
    c.setFont("Helvetica", 8)
    c.drawString(100, 50, "Documento de prueba generado automáticamente")
    
    c.save()
    buffer.seek(0)
    
    return buffer.getvalue()

def main():
    """Main function to create test document"""
    try:
        pdf_content = create_test_pdf()
        
        # Save to file
        test_file_path = "test_document.pdf"
        with open(test_file_path, "wb") as f:
            f.write(pdf_content)
            
        print("OK Documento de prueba creado:", test_file_path)
        
    except Exception as e:
        print("ERROR Error al crear el documento de prueba:", str(e))
        import traceback
        print(traceback.format_exc())

if __name__ == "__main__":
    main()
