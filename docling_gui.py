#!/usr/bin/env python3
"""
Docling GUI - Interfaz gráfica para convertir documentos a formatos compatibles con Gen AI.
"""

import sys
import os
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QFileDialog, QListWidget, QComboBox, QLabel,
    QProgressBar, QGroupBox, QMessageBox, QSplitter
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QIcon, QDragEnterEvent, QDropEvent


class ConversionWorker(QThread):
    """Worker thread for document conversion to keep GUI responsive"""
    progress_updated = pyqtSignal(int, str)  # (percentage, message)
    conversion_complete = pyqtSignal(str)    # (message)
    conversion_error = pyqtSignal(str)       # (error message)
    
    def __init__(self, files, output_format, output_dir):
        super().__init__()
        self.files = files
        self.output_format = output_format
        self.output_dir = output_dir
        
    def run(self):
        try:
            from docling.document_converter import DocumentConverter
            import gc
            
            total_files = len(self.files)
            for i, file_path in enumerate(self.files):
                progress = int((i + 1) / total_files * 100)
                self.progress_updated.emit(progress, f"Convirtiendo {os.path.basename(file_path)}...")
                
                # Create new converter instance for each document to avoid memory leaks
                converter = DocumentConverter()
                try:
                    # Convert document
                    result = converter.convert(str(file_path))
                    doc = result.document
                    
                    # Export
                    if self.output_format == "markdown":
                        content = doc.export_to_markdown()
                        extension = "md"
                    elif self.output_format == "json":
                        import json
                        content = json.dumps(doc.export_to_dict(), indent=2, ensure_ascii=False)
                        extension = "json"
                    elif self.output_format == "text":
                        # Markdown sin sintaxis especial
                        md = doc.export_to_markdown()
                        import re
                        content = re.sub(r"[#*`_\[\]()>|!\-]+", "", md)
                        extension = "txt"
                    
                    # Save to file
                    filename = os.path.splitext(os.path.basename(file_path))[0]
                    output_path = os.path.join(self.output_dir, f"{filename}.{extension}")
                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                        
                finally:
                    # Explicitly free resources for each document
                    try:
                        del result
                        del doc
                    except:
                        pass
                    del converter
                    gc.collect()
                    
            self.conversion_complete.emit(f"✅ Conversión completada! {total_files} archivo(s) procesado(s).")
            
        except Exception as e:
            self.conversion_error.emit(f"❌ Error: {str(e)}")


class DoclingGUI(QMainWindow):
    """Main GUI window for Docling Converter"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Docling Converter - Convertir documentos para Gen AI")
        self.setMinimumSize(800, 600)
        
        # Initialize variables
        self.selected_files = []
        self.output_dir = ""
        self.output_format = "markdown"
        
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # File selection section
        file_section = QGroupBox("1. Selecciona archivos de entrada")
        file_section.setToolTip("Selecciona uno o más archivos para convertir. Soporta PDF, DOCX, HTML, PPTX, XLSX y más.")
        file_layout = QVBoxLayout(file_section)
        
        # File list
        self.file_list = QListWidget()
        self.file_list.setToolTip("Archivos seleccionados para conversion")
        self.file_list.setAcceptDrops(True)
        self.file_list.setDragDropMode(QListWidget.DragDropMode.DragDrop)
        file_layout.addWidget(self.file_list)
        
        # File control buttons
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("➕ Agregar Archivos")
        self.add_button.setToolTip("Agregar archivos desde el sistema")
        self.add_button.clicked.connect(self.add_files)
        
        self.remove_button = QPushButton("➖ Quitar Archivo")
        self.remove_button.setToolTip("Quitar el archivo seleccionado de la lista")
        self.remove_button.clicked.connect(self.remove_file)
        self.remove_button.setEnabled(False)
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.remove_button)
        file_layout.addLayout(button_layout)
        
        # Output options section
        output_section = QGroupBox("2. Opciones de salida")
        output_section.setToolTip("Configura el formato de salida y la carpeta de destino")
        output_layout = QVBoxLayout(output_section)
        
        # Format selection
        format_layout = QHBoxLayout()
        format_label = QLabel("Formato de salida:")
        format_label.setToolTip("Formato en el que se exportará el documento")
        self.format_combo = QComboBox()
        self.format_combo.addItems(["markdown", "json", "text"])
        self.format_combo.setToolTip(
            "markdown: Formato estructurado para Gen AI\n"
            "json: Representación detallada y estructurada\n"
            "text: Contenido sin formato para uso simple"
        )
        self.format_combo.currentTextChanged.connect(self.set_output_format)
        
        format_layout.addWidget(format_label)
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        
        # Output directory selection
        dir_layout = QHBoxLayout()
        dir_label = QLabel("Carpeta de destino:")
        dir_label.setToolTip("Carpeta donde se guardarán los archivos convertidos")
        self.dir_button = QPushButton("📁 Seleccionar Carpeta")
        self.dir_button.setToolTip("Elegir la carpeta para guardar los resultados")
        self.dir_button.clicked.connect(self.select_output_dir)
        
        self.dir_label = QLabel("No seleccionado")
        self.dir_label.setToolTip("Ruta de la carpeta de destino")
        
        dir_layout.addWidget(dir_label)
        dir_layout.addWidget(self.dir_button)
        dir_layout.addWidget(self.dir_label)
        dir_layout.addStretch()
        
        output_layout.addLayout(format_layout)
        output_layout.addLayout(dir_layout)
        
        # Action buttons
        action_layout = QHBoxLayout()
        self.convert_button = QPushButton("▶️ Convertir")
        self.convert_button.setToolTip("Iniciar el proceso de conversion")
        self.convert_button.clicked.connect(self.start_conversion)
        self.convert_button.setEnabled(False)
        
        self.clear_button = QPushButton("🔄 Limpiar Lista")
        self.clear_button.setToolTip("Eliminar todos los archivos de la lista")
        self.clear_button.clicked.connect(self.clear_list)
        
        action_layout.addWidget(self.convert_button)
        action_layout.addWidget(self.clear_button)
        action_layout.addStretch()
        
        # Progress indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setToolTip("Progreso de la conversión")
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        
        # Status label
        self.status_label = QLabel("Estado: Listo")
        self.status_label.setToolTip("Estado de la aplicación")
        
        # Add all sections to main layout
        splitter = QSplitter(Qt.Orientation.Vertical)
        splitter.addWidget(file_section)
        splitter.addWidget(output_section)
        
        main_layout.addWidget(splitter)
        main_layout.addLayout(action_layout)
        main_layout.addWidget(self.progress_bar)
        main_layout.addWidget(self.status_label)
        
        # Connect signals
        self.file_list.itemSelectionChanged.connect(self.update_remove_button)
        
    def add_files(self):
        """Open file dialog to select documents"""
        file_dialog = QFileDialog()
        file_dialog.setFileMode(QFileDialog.FileMode.ExistingFiles)
        file_dialog.setNameFilter("Documentos (*.pdf *.docx *.html *.pptx *.xlsx *.txt *.md);;Todos los archivos (*)")
        if file_dialog.exec():
            files = file_dialog.selectedFiles()
            for file_path in files:
                if file_path not in self.selected_files:
                    self.selected_files.append(file_path)
                    self.file_list.addItem(file_path)
            self.update_convert_button()
            
    def remove_file(self):
        """Remove selected file from the list"""
        current_item = self.file_list.currentItem()
        if current_item:
            file_path = current_item.text()
            if file_path in self.selected_files:
                self.selected_files.remove(file_path)
            self.file_list.takeItem(self.file_list.row(current_item))
            self.update_convert_button()
            
    def clear_list(self):
        """Clear all files from the list"""
        self.file_list.clear()
        self.selected_files = []
        self.update_convert_button()
        
    def select_output_dir(self):
        """Select output directory for converted files"""
        dir_dialog = QFileDialog()
        dir_dialog.setFileMode(QFileDialog.FileMode.Directory)
        if dir_dialog.exec():
            self.output_dir = dir_dialog.selectedFiles()[0]
            self.dir_label.setText(self.output_dir)
            self.update_convert_button()
            
    def set_output_format(self, format_text):
        """Set the output format"""
        self.output_format = format_text
        
    def update_remove_button(self):
        """Enable/disable remove button based on selection"""
        self.remove_button.setEnabled(self.file_list.currentItem() is not None)
        
    def update_convert_button(self):
        """Enable/disable convert button based on selections"""
        has_files = len(self.selected_files) > 0
        has_dir = bool(self.output_dir)
        self.convert_button.setEnabled(has_files and has_dir)
        
    def start_conversion(self):
        """Start the conversion process"""
        # Disable controls during conversion
        self.convert_button.setEnabled(False)
        self.add_button.setEnabled(False)
        self.remove_button.setEnabled(False)
        self.clear_button.setEnabled(False)
        self.dir_button.setEnabled(False)
        self.format_combo.setEnabled(False)
        
        # Reset progress
        self.progress_bar.setValue(0)
        self.status_label.setText("Estado: Iniciando conversión...")
        
        # Create and start worker thread
        self.worker = ConversionWorker(
            self.selected_files,
            self.output_format,
            self.output_dir
        )
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.conversion_complete.connect(self.conversion_complete)
        self.worker.conversion_error.connect(self.conversion_error)
        self.worker.start()
        
    def update_progress(self, percentage, message):
        """Update progress bar and status"""
        self.progress_bar.setValue(percentage)
        self.status_label.setText(f"Estado: {message}")
        
    def conversion_complete(self, message):
        """Handle conversion completion"""
        self.status_label.setText(message)
        self.progress_bar.setValue(100)
        
        # Re-enable controls
        self.convert_button.setEnabled(True)
        self.add_button.setEnabled(True)
        self.remove_button.setEnabled(True)
        self.clear_button.setEnabled(True)
        self.dir_button.setEnabled(True)
        self.format_combo.setEnabled(True)
        
        QMessageBox.information(self, "Éxito", message)
        
    def conversion_error(self, error_message):
        """Handle conversion errors"""
        self.status_label.setText(error_message)
        
        # Re-enable controls
        self.convert_button.setEnabled(True)
        self.add_button.setEnabled(True)
        self.remove_button.setEnabled(True)
        self.clear_button.setEnabled(True)
        self.dir_button.setEnabled(True)
        self.format_combo.setEnabled(True)
        
        QMessageBox.critical(self, "Error", error_message)
        
    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter event for file drops"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            
    def dropEvent(self, event: QDropEvent):
        """Handle drop event for files"""
        urls = event.mimeData().urls()
        for url in urls:
            file_path = url.toLocalFile()
            if file_path not in self.selected_files:
                self.selected_files.append(file_path)
                self.file_list.addItem(file_path)
        self.update_convert_button()


def main():
    """Main entry point for the application"""
    app = QApplication(sys.argv)
    
    # Check if docling is installed
    try:
        import docling
        from docling.document_converter import DocumentConverter
    except ImportError:
        QMessageBox.critical(None, "Error", "Docling no está instalado.\n\nInstalalo con:\n  pip install docling")
        return 1
        
    # Create and show the main window
    window = DoclingGUI()
    window.show()
    
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
