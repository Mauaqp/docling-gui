#!/usr/bin/env python3
"""
run_docling.py — Convierte documentos (PDF, DOCX, HTML, etc.) a Markdown usando Docling.

Uso:
    python run_docling.py <ruta_o_url_del_documento> [opciones]

Ejemplos:
    python run_docling.py documento.pdf
    python run_docling.py https://arxiv.org/pdf/2408.09869
    python run_docling.py informe.pdf --output resultado.md
    python run_docling.py informe.pdf --format json
    python run_docling.py informe.pdf --output resultado.md --format markdown

Instalación de dependencias:
    pip install docling
"""

import argparse
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convierte documentos a Markdown (u otros formatos) usando Docling.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "source",
        help="Ruta local o URL del documento a convertir.",
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="Archivo de salida. Si no se especifica, imprime en consola.",
    )
    parser.add_argument(
        "--format", "-f",
        choices=["markdown", "json", "text"],
        default="markdown",
        help="Formato de salida: markdown (default), json, o text.",
    )
    return parser.parse_args()


def check_docling():
    try:
        from docling.document_converter import DocumentConverter  # noqa: F401
    except ImportError:
        print("ERROR Docling no está instalado.")
        print("   Instálalo con:  pip install docling")
        sys.exit(1)


def convert_document(source: str, fmt: str) -> str:
    from docling.document_converter import DocumentConverter
    import gc

    print("INFO Convirtiendo:", source)
    converter = DocumentConverter()
    try:
        result = converter.convert(source)
        doc = result.document

        if fmt == "markdown":
            return doc.export_to_markdown()
        elif fmt == "json":
            return doc.export_to_dict().__str__()  # dict → str; usa json.dumps para bonito
        elif fmt == "text":
            # Markdown sin sintaxis especial es suficientemente legible como texto plano
            md = doc.export_to_markdown()
            import re
            text = re.sub(r"[#*`_\[\]()>|!\-]+", "", md)
            return text
        else:
            raise ValueError(f"Formato desconocido: {fmt}")
    finally:
        # Explicitly free resources and run garbage collector
        del result
        del doc
        del converter
        gc.collect()


def save_or_print(content: str, output_path: str | None, fmt: str):
    if output_path:
        path = Path(output_path)
        path.write_text(content, encoding="utf-8")
        print("OK Resultado guardado en:", path.resolve())
    else:
        print("\n" + "=" * 60)
        print(f"  RESULTADO ({fmt.upper()})")
        print("=" * 60 + "\n")
        print(content)


def main():
    args = parse_args()
    check_docling()

    try:
        content = convert_document(args.source, args.format)
        save_or_print(content, args.output, args.format)
    except Exception as e:
        print("ERROR Error durante la conversión:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
