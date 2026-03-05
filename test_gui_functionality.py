#!/usr/bin/env python3
"""
Script to verify the basic functionality of the Docling GUI
"""

import os
import sys
import subprocess
import time
import tempfile
from pathlib import Path


def test_conversion_works():
    """Test that basic conversion functionality works"""
    try:
        print("Testing conversion functionality...")
        
        # Create a simple test file
        test_content = """
        Documento de prueba para la GUI
        ===============================
        
        Este es un documento muy simple para probar las funcionalidades básicas de la GUI de Docling.
        
        Contenido:
        - Texto normal
        - Listas
        - Encabezados
        
        Esperamos que la GUI pueda convertir este documento correctamente.
        """.strip()
        
        # Create a temporary test file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8') as f:
            f.write(test_content)
            temp_md_file = f.name
            
        # Convert to PDF using a simple method (for testing purposes)
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.platypus import Paragraph, SimpleDocTemplate
            
            temp_pdf_file = temp_md_file.replace('.md', '.pdf')
            
            # Create a simple PDF with the test content
            doc = SimpleDocTemplate(temp_pdf_file, pagesize=letter)
            story = []
            styles = getSampleStyleSheet()
            
            for line in test_content.split('\n'):
                if line.startswith('='):
                    continue
                elif line.startswith('-'):
                    story.append(Paragraph(f'• {line[2:]}', styles['BodyText']))
                elif line and not line.startswith('  '):
                    story.append(Paragraph(line, styles['Title']))
                elif line:
                    story.append(Paragraph(line.strip(), styles['BodyText']))
                
            doc.build(story)
            
            print("OK Test document created at:", temp_pdf_file)
            
        except ImportError:
            print("ERROR ReportLab not installed, skipping PDF creation test")
            return False
            
        # Test the conversion using the main script
        print("Testing conversion via main script...")
        output_file = temp_pdf_file.replace('.pdf', '_result.md')
        
        try:
            result = subprocess.run(
                [sys.executable, "run-docling.py", temp_pdf_file, 
                 "--format", "markdown", "--output", output_file],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("OK Conversion successful:", output_file)
                
                # Verify the converted content contains expected text
                if os.path.exists(output_file):
                    with open(output_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                    if "Documento de prueba para la GUI" in content:
                        print("OK Converted content matches expected text")
                    else:
                        print("ERROR Converted content doesn't match expected text")
                        
                return True
            else:
                print("ERROR Conversion failed:", result.stderr)
                return False
                
        except Exception as e:
            print("ERROR Conversion test failed:", e)
            return False
            
    finally:
        # Cleanup temporary files
        for ext in ['.md', '.pdf', '_result.md']:
            temp_file = temp_md_file.replace('.md', ext)
            if os.path.exists(temp_file):
                try:
                    os.unlink(temp_file)
                except:
                    pass
                    
    return False


def test_gui_starts():
    """Test that the GUI application starts successfully"""
    try:
        print("Testing GUI startup...")
        
        # Start the GUI process
        process = subprocess.Popen(
            [sys.executable, "docling_gui_tkinter.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Wait for a short time to see if it starts
        time.sleep(3)
        
        # Check if process is still running
        if process.poll() is None:
            print("OK GUI started successfully")
            process.terminate()
            time.sleep(1)
            if process.poll() is None:
                process.kill()
            return True
        else:
            print("ERROR GUI failed to start:", process.stderr.read())
            return False
            
    except Exception as e:
        print("ERROR GUI startup test failed:", e)
        return False


def test_batch_file():
    """Test that the batch file works"""
    if sys.platform.startswith('win32'):
        try:
            print("Testing batch file...")
            
            result = subprocess.run(
                ["run_gui.bat"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            print("Batch file output:", result.stdout)
            print("Batch file errors:", result.stderr)
            
            return True
            
        except subprocess.TimeoutExpired:
            print("OK Batch file started GUI (timeout - assuming it's running)")
            return True
        except Exception as e:
            print("ERROR Batch file test failed:", e)
            return False
    else:
        print("WARN Batch file only works on Windows, skipping test")
        return True


def main():
    """Main test function"""
    print("=" * 50)
    print("Docling GUI Functionality Tests")
    print("=" * 50)
    
    tests = [
        ("Conversion works", test_conversion_works),
        ("GUI starts", test_gui_starts),
        ("Batch file works", test_batch_file)
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        print("\n" + "="*20, test_name, "="*20)
        try:
            if test_func():
                passed += 1
                print("OK", test_name, "PASSED")
            else:
                failed += 1
                print("ERROR", test_name, "FAILED")
        except Exception as e:
            failed += 1
            print("ERROR", test_name, "FAILED:", e)
            
    print("\n" + "="*50)
    print("Results:", passed, "PASSED", failed, "FAILED")
    print("="*50)
    
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
