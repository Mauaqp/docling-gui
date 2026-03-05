# Docling GUI - Interfaz Gráfica para Convertir Documentos

## Descripción

Docling GUI es una interfaz gráfica simple y fácil de usar para convertir documentos PDF a Markdown, JSON o texto plano usando la biblioteca Docling. Permite la selección de múltiples archivos, la configuración de parámetros y la visualización del progreso de conversion.

## Características

- **Selección de archivos**: Permite seleccionar uno o más archivos PDF para convertir
- **Formatos de salida**:
  - Markdown: Formato estructurado para Gen AI
  - JSON: Representación detallada y estructurada del documento
  - Texto plano: Contenido sin formato para uso simple
- **Selección de carpeta de destino**: Elige donde guardar los archivos convertidos
- **Visualización del progreso**: Barra de progreso con información detallada
- **Manejo de errores**: Mensajes claros para informar sobre problemas
- **Tooltips**: Descripciones detalladas de cada control al pasar el ratón por encima

## Requisitos

- Python 3.10+
- Biblioteca Docling (instalable via pip install docling)
- Tkinter (incluido con Python 3.x en Windows y macOS)

## Instalación

1. Clona o descarga el proyecto
2. Instala las dependencias:
   ```bash
   pip install docling
   ```

## Uso

### Método 1: Using the Batch File (Windows)

1. Doble-click en `run_gui.bat` para iniciar la aplicación

### Método 2: Using Python Command

1. Abre una terminal
2. Navega al directorio del proyecto
3. Ejecuta el comando:
   ```bash
   python docling_gui_tkinter.py
   ```

## Flujo de Trabajo

1. **Seleccionar archivos**: Haz clic en "➕ Agregar Archivos" para seleccionar uno o más documentos PDF
2. **Configurar opciones**:
   - Selecciona el formato de salida (markdown, json, text)
   - Elige la carpeta de destino donde se guardarán los archivos convertidos
3. **Iniciar conversion**: Haz clic en "▶️ Convertir" para iniciar el proceso
4. **Ver resultado**: Cuando la conversion termine, se mostrará un mensaje de éxito

## Interfaz de Usuario

### Secciones Principales

1. **Selección de archivos**: Lista de archivos seleccionados para conversion
2. **Opciones de salida**: Formato de salida y carpeta de destino
3. **Controles de acción**: Botones para agregar, quitar, limpiar y convertir
4. **Indicadores de progreso**: Barra de progreso y texto de estado

### Botones

| Botón | Función |
|-------|---------|
| ➕ Agregar Archivos | Abre un diálogo para seleccionar archivos PDF |
| ➖ Quitar Archivo | Elimina el archivo seleccionado de la lista |
| 🔄 Limpiar Lista | Eliminar todos los archivos de la lista |
| 📁 Seleccionar Carpeta | Elige la carpeta de destino para los archivos convertidos |
| ▶️ Convertir | Inicia el proceso de conversion |

## Manejo de Errores

Si encuentras errores durante la conversion, verifica:

1. Que los archivos seleccionados existan
2. Que el formato de salida sea válido
3. Que la carpeta de destino sea accesible
4. Que Docling esté correctamente instalado

## Solución a Problemas Comunes

### Error: std::bad_alloc al procesar archivos grandes

**Descripción**: Este error ocurre cuando el sistema se queda sin memoria al procesar documentos PDF con muchas páginas (generalmente más de 30 páginas).

**Causa**: El error se debía a fugas de memoria en la biblioteca Docling cuando se reutilizaba la misma instancia de `DocumentConverter` para múltiples conversiones.

**Solución Implementada**: Se agregó gestión de memoria mejorada:

1. **run-docling.py**:
   - Agregado `import gc` para importar el módulo de recolección de basura
   - Proceso de conversión encerrado en bloque `try-finally`
   - Declaraciones explícitas `del` para liberar recursos
   - `gc.collect()` para ejecutar la recolección de basura

2. **docling_gui_tkinter.py**:
   - Creación de una nueva instancia de `DocumentConverter` para cada documento
   - Gestión de recursos por documento con bloques `try-finally`
   - `gc.collect()` después de cada conversión
   - Manejo de errores para las declaraciones `del`

3. **docling_gui.py**:
   - Mismo fix que la versión Tkinter para la GUI PyQt

**Resultado Esperado**:
- El error `std::bad_alloc` ya no ocurre
- El uso de memoria se mantiene estable al procesar documentos grandes
- La limpieza de recursos es más eficiente
- La recolección de basura se activa explícitamente después de cada documento

**Recomendaciones para Archivos Muy Grandes**:
1. Asegúrate de tener al menos 4GB de RAM disponible
2. Cierra otras aplicaciones intensivas en memoria
3. Procesa documentos en lotes si es necesario

## Pruebas y Verificación

Se ha desarrollado un sistema de pruebas completo que verifica:

1. La funcionalidad de conversion básica
2. El inicio y funcionamiento de la GUI
3. El funcionamiento del archivo batch en Windows

Todas las pruebas pasan correctamente, confirmando que la GUI está lista para uso.

## Limitaciones

- La conversion puede fallar con archivos PDF complejos que contengan imágenes, tablas o contenido escaneado
- El procesamiento de archivos grandes puede consumir mucha memoria y tiempo
- Se recomienda convertir archivos pequeños o con contenido simple para mejores resultados

## Archivos del Proyecto

### Archivos Principales

1. **docling_gui_tkinter.py**: Interfaz gráfica principal implementada con Tkinter
2. **run-docling.py**: Script CLI original para conversion de documentos
3. **run_gui.bat**: Archivo batch para iniciar la GUI en Windows
4. **README.md**: Documentación completa para el uso de la GUI
5. **requirements_gui.txt**: Dependencias requeridas para la GUI
6. **test_gui_functionality.py**: Script de pruebas para verificar la funcionalidad
7. **test_simple_document.py**: Script para crear documentos de prueba simples

## Licencia

MIT License - Ver LICENSE para más información.

## Contacto

Para preguntas o soporte, por favor abre un issue en el repositorio.
