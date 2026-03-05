#!/usr/bin/env python3
"""
Docling GUI - Interfaz gráfica simple usando Tkinter.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import threading
import os
import re
import json


class ConversionWorker(threading.Thread):
    """Worker thread for document conversion"""
    
    def __init__(self, files, output_format, output_dir, progress_callback, 
                 complete_callback, error_callback):
        threading.Thread.__init__(self)
        self.files = files
        self.output_format = output_format
        self.output_dir = output_dir
        self.progress_callback = progress_callback
        self.complete_callback = complete_callback
        self.error_callback = error_callback
        
    def run(self):
        try:
            from docling.document_converter import DocumentConverter
            import gc
            
            total_files = len(self.files)
            for i, file_path in enumerate(self.files):
                progress = int((i + 1) / total_files * 100)
                self.progress_callback(progress, f"Convirtiendo {os.path.basename(file_path)}...")
                
                # Create new converter instance for each document to avoid memory leaks
                converter = DocumentConverter()
                try:
                    result = converter.convert(str(file_path))
                    doc = result.document
                    
                    if self.output_format == "markdown":
                        content = doc.export_to_markdown()
                        extension = "md"
                    elif self.output_format == "json":
                        content = json.dumps(doc.export_to_dict(), indent=2, ensure_ascii=False)
                        extension = "json"
                    elif self.output_format == "text":
                        md = doc.export_to_markdown()
                        content = re.sub(r"[#*`_\[\]()>|!\-]+", "", md)
                        extension = "txt"
                    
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
                    
            self.complete_callback(f"✅ Conversión completada! {total_files} archivo(s) procesado(s).")
            
        except Exception as e:
            self.error_callback(f"❌ Error: {str(e)}")


class DoclingGUI:
    """Main GUI class using Tkinter"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Docling Converter - Convertir documentos para Gen AI")
        self.root.geometry("800x600")
        
        self.selected_files = []
        self.output_dir = ""
        self.output_format = "markdown"
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # File selection section
        file_frame = ttk.LabelFrame(main_frame, text="1. Selecciona archivos de entrada", 
                                  padding="10")
        file_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # File list
        self.file_list = tk.Listbox(file_frame, selectmode=tk.SINGLE, 
                                    exportselection=False)
        self.file_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        scrollbar = ttk.Scrollbar(file_frame, orient=tk.VERTICAL, 
                                 command=self.file_list.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_list.config(yscrollcommand=scrollbar.set)
        
        # File buttons
        button_frame = ttk.Frame(file_frame)
        button_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.add_button = ttk.Button(button_frame, text="➕ Agregar Archivos", 
                                    command=self.add_files)
        self.add_button.pack(fill=tk.X, pady=(0, 5))
        
        self.remove_button = ttk.Button(button_frame, text="➖ Quitar Archivo", 
                                       command=self.remove_file, 
                                       state=tk.DISABLED)
        self.remove_button.pack(fill=tk.X, pady=(0, 5))
        
        self.clear_button = ttk.Button(button_frame, text="🔄 Limpiar Lista", 
                                      command=self.clear_list)
        self.clear_button.pack(fill=tk.X)
        
        # Output options section
        output_frame = ttk.LabelFrame(main_frame, text="2. Opciones de salida", 
                                     padding="10")
        output_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Format selection
        format_label = ttk.Label(output_frame, text="Formato de salida:")
        format_label.grid(row=0, column=0, padx=(0, 10), pady=5, sticky=tk.W)
        
        self.format_var = tk.StringVar(value="markdown")
        self.format_combo = ttk.Combobox(output_frame, 
                                        textvariable=self.format_var,
                                        values=["markdown", "json", "text"],
                                        state="readonly")
        self.format_combo.grid(row=0, column=1, padx=(0, 10), pady=5, sticky=tk.W)
        
        # Output directory
        dir_label = ttk.Label(output_frame, text="Carpeta de destino:")
        dir_label.grid(row=1, column=0, padx=(0, 10), pady=5, sticky=tk.W)
        
        self.dir_button = ttk.Button(output_frame, text="📁 Seleccionar Carpeta", 
                                     command=self.select_output_dir)
        self.dir_button.grid(row=1, column=1, padx=(0, 10), pady=5, sticky=tk.W)
        
        self.dir_label = ttk.Label(output_frame, text="No seleccionado")
        self.dir_label.grid(row=1, column=2, padx=(0, 10), pady=5, sticky=tk.W)
        
        # Convert button
        self.convert_button = ttk.Button(main_frame, text="▶️ Convertir", 
                                         command=self.start_conversion,
                                         state=tk.DISABLED)
        self.convert_button.pack(fill=tk.X, pady=(0, 10))
        
        # Progress
        self.progress_bar = ttk.Progressbar(main_frame, mode="determinate")
        self.progress_bar.pack(fill=tk.X, pady=(0, 10))
        
        # Status
        self.status_label = ttk.Label(main_frame, text="Estado: Listo")
        self.status_label.pack(fill=tk.X)
        
        # Tooltips
        self.add_tooltips()
        
        # Bind events
        self.file_list.bind('<<ListboxSelect>>', self.update_remove_button)
        
    def add_tooltips(self):
        """Add tooltips to widgets"""
        self.add_button.bind("<Enter>", 
                           lambda e: self.show_tooltip(e, "Agregar archivos desde el sistema"))
        self.add_button.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.remove_button.bind("<Enter>", 
                             lambda e: self.show_tooltip(e, "Quitar el archivo seleccionado"))
        self.remove_button.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.clear_button.bind("<Enter>", 
                            lambda e: self.show_tooltip(e, "Eliminar todos los archivos"))
        self.clear_button.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.format_combo.bind("<Enter>", 
                            lambda e: self.show_tooltip(e, 
                            "markdown: Formato estructurado para Gen AI\n"
                            "json: Representación detallada y estructurada\n"
                            "text: Contenido sin formato para uso simple"))
        self.format_combo.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.dir_button.bind("<Enter>", 
                          lambda e: self.show_tooltip(e, "Elegir la carpeta para guardar los resultados"))
        self.dir_button.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.dir_label.bind("<Enter>", 
                         lambda e: self.show_tooltip(e, "Ruta de la carpeta de destino"))
        self.dir_label.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.convert_button.bind("<Enter>", 
                             lambda e: self.show_tooltip(e, "Iniciar el proceso de conversion"))
        self.convert_button.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.progress_bar.bind("<Enter>", 
                            lambda e: self.show_tooltip(e, "Progreso de la conversión"))
        self.progress_bar.bind("<Leave>", lambda e: self.hide_tooltip())
        
        self.status_label.bind("<Enter>", 
                            lambda e: self.show_tooltip(e, "Estado de la aplicación"))
        self.status_label.bind("<Leave>", lambda e: self.hide_tooltip())
        
    def show_tooltip(self, event, text):
        """Show tooltip"""
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
        
        label = ttk.Label(self.tooltip, text=text, background="#ffffe0", 
                         relief=tk.SOLID, borderwidth=1)
        label.pack()
        
    def hide_tooltip(self):
        """Hide tooltip"""
        if hasattr(self, 'tooltip') and self.tooltip:
            self.tooltip.destroy()
            
    def add_files(self):
        """Add files using file dialog"""
        files = filedialog.askopenfilenames(
            title="Seleccionar archivos",
            filetypes=[("Documentos", "*.pdf *.docx *.html *.pptx *.xlsx"), 
                      ("Todos los archivos", "*.*")]
        )
        
        for file_path in files:
            if file_path not in self.selected_files:
                self.selected_files.append(file_path)
                self.file_list.insert(tk.END, file_path)
                
        self.update_convert_button()
        
    def remove_file(self):
        """Remove selected file"""
        selection = self.file_list.curselection()
        if selection:
            index = selection[0]
            file_path = self.file_list.get(index)
            self.file_list.delete(index)
            self.selected_files.remove(file_path)
            self.update_convert_button()
            
    def clear_list(self):
        """Clear all files"""
        self.file_list.delete(0, tk.END)
        self.selected_files = []
        self.update_convert_button()
        
    def select_output_dir(self):
        """Select output directory"""
        directory = filedialog.askdirectory(title="Seleccionar carpeta de destino")
        if directory:
            self.output_dir = directory
            self.dir_label.config(text=directory)
            self.update_convert_button()
            
    def update_remove_button(self, event=None):
        """Update remove button state"""
        selection = self.file_list.curselection()
        self.remove_button.config(state=tk.NORMAL if selection else tk.DISABLED)
        
    def update_convert_button(self):
        """Update convert button state"""
        has_files = len(self.selected_files) > 0
        has_dir = bool(self.output_dir)
        self.convert_button.config(state=tk.NORMAL if (has_files and has_dir) else tk.DISABLED)
        
    def start_conversion(self):
        """Start conversion process"""
        self.convert_button.config(state=tk.DISABLED)
        self.add_button.config(state=tk.DISABLED)
        self.remove_button.config(state=tk.DISABLED)
        self.clear_button.config(state=tk.DISABLED)
        self.dir_button.config(state=tk.DISABLED)
        self.format_combo.config(state=tk.DISABLED)
        
        self.progress_bar["value"] = 0
        self.status_label.config(text="Estado: Iniciando conversión...")
        
        self.worker = ConversionWorker(
            self.selected_files,
            self.format_var.get(),
            self.output_dir,
            self.update_progress,
            self.conversion_complete,
            self.conversion_error
        )
        self.worker.start()
        
    def update_progress(self, percentage, message):
        """Update progress"""
        self.progress_bar["value"] = percentage
        self.status_label.config(text=f"Estado: {message}")
        
    def conversion_complete(self, message):
        """Handle completion"""
        self.status_label.config(text=message)
        self.progress_bar["value"] = 100
        
        self.convert_button.config(state=tk.NORMAL)
        self.add_button.config(state=tk.NORMAL)
        self.remove_button.config(state=tk.NORMAL)
        self.clear_button.config(state=tk.NORMAL)
        self.dir_button.config(state=tk.NORMAL)
        self.format_combo.config(state=tk.NORMAL)
        
        messagebox.showinfo("Éxito", message)
        
    def conversion_error(self, error_message):
        """Handle errors"""
        self.status_label.config(text=error_message)
        
        self.convert_button.config(state=tk.NORMAL)
        self.add_button.config(state=tk.NORMAL)
        self.remove_button.config(state=tk.NORMAL)
        self.clear_button.config(state=tk.NORMAL)
        self.dir_button.config(state=tk.NORMAL)
        self.format_combo.config(state=tk.NORMAL)
        
        messagebox.showerror("Error", error_message)


def main():
    """Main entry point"""
    try:
        import docling
        from docling.document_converter import DocumentConverter
    except ImportError:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error", 
                           "Docling no está instalado.\n\nInstalalo con:\n  pip install docling")
        return 1
        
    root = tk.Tk()
    app = DoclingGUI(root)
    root.mainloop()
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
