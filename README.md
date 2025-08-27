# 🤖 Sistema RAG Q&A Inteligente con Agentes LangChain / Intelligent RAG Q&A System with LangChain Agents

[English](#english) | [Español](#español)

A sophisticated **Retrieval-Augmented Generation (RAG)** system powered by **Google Gemini AI** and **LangChain Agents** that enables intelligent document analysis and question-answering capabilities.

### ✨ Features

#### 🎯 Core Functionality
- **Multi-format Document Support**: PDF, DOCX, DOC, CSV, XLSX files
- **Intelligent Text Chunking**: Smart text splitting with configurable parameters
- **Vector Database Integration**: ChromaDB for efficient similarity search
- **Advanced Agent System**: Multiple agent modes for different use cases

#### 🤖 Agent Capabilities
- **Simple RAG**: Basic document retrieval and question answering
- **Document Analyst**: Advanced document analysis with summary generation
- **Multi-Tool Agent**: Comprehensive document processing with multiple tools
- **Research Assistant**: Enhanced research capabilities with analytics

#### 🛠️ Advanced Tools
- **Document Search**: Semantic search through uploaded documents
- **Document Analytics**: Word frequency, statistics, and insights
- **Summary Generation**: Automatic document summarization
- **Conversation Memory**: Persistent chat history across sessions

#### ⚙️ Customizable Settings
- Adjustable chunk size and overlap
- Batch processing configuration
- Memory management options
- Processing limits and delays

### 🚀 Quick Start

#### Prerequisites
- Python 3.8+
- Google AI API Key (Gemini)
- Required dependencies (see requirements.txt)

#### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/rag-qa-system.git
   cd rag-qa-system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Access the interface**
   - Open your browser and navigate to `http://localhost:8501`
   - Enter your Google AI API key in the sidebar
   - Upload documents and start asking questions!

### 🔧 Configuration

#### API Setup
1. Get your Google AI API key from [Google AI Studio](https://aistudio.google.com/)
2. Enter the API key in the sidebar configuration panel

#### Document Processing Settings
- **Chunk Size**: 500-2000 tokens (default: 1000)
- **Chunk Overlap**: 50-300 tokens (default: 100)
- **Max Chunks**: 5-100 per document (default: 50)
- **Batch Size**: 1-20 documents (default: 10)

#### Agent Configuration
- **Agent Modes**: Choose from 4 different agent types
- **Max Iterations**: Control agent reasoning depth
- **Memory**: Enable/disable conversation history

### 📁 Supported File Formats

| Format | Extension | Features |
|--------|-----------|----------|
| PDF | `.pdf` | Multi-page support, metadata extraction |
| Microsoft Word | `.docx`, `.doc` | Full text extraction, formatting preservation |
| Excel | `.xlsx` | Multi-sheet processing, cell data extraction |
| CSV | `.csv` | Structured data processing, header recognition |

### 🏗️ Architecture

```
├── Document Processing Layer
│   ├── PDF Loader (PyPDF)
│   ├── Word Processor (docx2txt)
│   ├── Excel Handler (openpyxl)
│   └── CSV Parser (pandas)
├── Text Processing
│   ├── Smart Text Splitter
│   ├── Chunk Optimization
│   └── Metadata Extraction
├── Vector Store (ChromaDB)
│   ├── Google Embeddings
│   ├── Similarity Search
│   └── Persistence Layer
├── Agent Framework (LangChain)
│   ├── ReactJS Agent
│   ├── Custom Tools
│   ├── Memory Management
│   └── Callback Handlers
└── User Interface (Streamlit)
    ├── Document Upload
    ├── Configuration Panel
    ├── Chat Interface
    └── Analytics Dashboard
```

### 🔬 Agent Modes Explained

#### Simple RAG
Basic retrieval-augmented generation for straightforward Q&A.

#### Document Analyst
Advanced analysis capabilities including:
- Document summarization
- Statistical analysis
- Content insights

#### Multi-Tool Agent
Comprehensive document processing with:
- Search capabilities
- Analytics tools
- Summary generation
- Cross-document analysis

#### Research Assistant
Enhanced research features:
- Deep document analysis
- Comparative studies
- Trend identification
- Research insights

### 🚀 Deployment

#### Railway Deployment
This project is configured for easy deployment on Railway:

```bash
railway up
```

The `railway.json` configuration handles:
- Nixpacks build system
- Streamlit startup command
- Replica management

#### Docker Deployment
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py"]
```

### 📊 Performance Features

- **Optimized Document Processing**: Chunked loading prevents memory issues
- **Batch Processing**: Configurable batch sizes for large document sets
- **Efficient Embeddings**: Google's text-embedding-004 model
- **Smart Caching**: Document hash-based caching system
- **Memory Management**: Automatic cleanup and garbage collection

### 🔒 Security & Privacy

- **API Key Security**: Secure key handling with Streamlit secrets
- **Local Processing**: Documents processed locally, not sent to external services
- **Temporary Files**: Automatic cleanup of uploaded files
- **Memory Protection**: Session-based data isolation

---

## 🇪🇸 Español

Un sofisticado sistema de **Generación Aumentada por Recuperación (RAG)** potenciado por **Google Gemini AI** y **Agentes LangChain** que permite capacidades inteligentes de análisis de documentos y respuesta a preguntas.

### ✨ Características

#### 🎯 Funcionalidad Principal
- **Soporte Multi-formato**: Archivos PDF, DOCX, DOC, CSV, XLSX
- **Chunking Inteligente**: División inteligente de texto con parámetros configurables
- **Integración con Base de Datos Vectorial**: ChromaDB para búsqueda de similitud eficiente
- **Sistema de Agentes Avanzado**: Múltiples modos de agente para diferentes casos de uso

#### 🤖 Capacidades de Agentes
- **RAG Simple**: Recuperación básica de documentos y respuesta a preguntas
- **Analista de Documentos**: Análisis avanzado de documentos con generación de resúmenes
- **Agente Multi-Herramienta**: Procesamiento integral de documentos con múltiples herramientas
- **Asistente de Investigación**: Capacidades de investigación mejoradas con análisis

#### 🛠️ Herramientas Avanzadas
- **Búsqueda de Documentos**: Búsqueda semántica a través de documentos cargados
- **Analítica de Documentos**: Frecuencia de palabras, estadísticas e insights
- **Generación de Resúmenes**: Resumen automático de documentos
- **Memoria de Conversación**: Historial de chat persistente entre sesiones

#### ⚙️ Configuraciones Personalizables
- Tamaño de chunk y superposición ajustables
- Configuración de procesamiento por lotes
- Opciones de gestión de memoria
- Límites de procesamiento y retrasos

### 🚀 Inicio Rápido

#### Requisitos Previos
- Python 3.8+
- Clave API de Google AI (Gemini)
- Dependencias requeridas (ver requirements.txt)

#### Instalación

1. **Clonar el repositorio**
   ```bash
   git clone https://github.com/tuusuario/rag-qa-system.git
   cd rag-qa-system
   ```

2. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecutar la aplicación**
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Acceder a la interfaz**
   - Abre tu navegador y navega a `http://localhost:8501`
   - Introduce tu clave API de Google AI en la barra lateral
   - ¡Sube documentos y comienza a hacer preguntas!

### 🔧 Configuración

#### Configuración de API
1. Obtén tu clave API de Google AI desde [Google AI Studio](https://aistudio.google.com/)
2. Introduce la clave API en el panel de configuración de la barra lateral

#### Configuraciones de Procesamiento de Documentos
- **Tamaño de Chunk**: 500-2000 tokens (predeterminado: 1000)
- **Superposición de Chunk**: 50-300 tokens (predeterminado: 100)
- **Chunks Máximos**: 5-100 por documento (predeterminado: 50)
- **Tamaño de Lote**: 1-20 documentos (predeterminado: 10)

#### Configuración de Agentes
- **Modos de Agente**: Elige entre 4 tipos diferentes de agentes
- **Iteraciones Máximas**: Controla la profundidad de razonamiento del agente
- **Memoria**: Habilita/deshabilita el historial de conversación

### 📁 Formatos de Archivo Soportados

| Formato | Extensión | Características |
|---------|-----------|-----------------|
| PDF | `.pdf` | Soporte multi-página, extracción de metadatos |
| Microsoft Word | `.docx`, `.doc` | Extracción completa de texto, preservación de formato |
| Excel | `.xlsx` | Procesamiento multi-hoja, extracción de datos de celda |
| CSV | `.csv` | Procesamiento de datos estructurados, reconocimiento de encabezados |

### 🏗️ Arquitectura

```
├── Capa de Procesamiento de Documentos
│   ├── Cargador PDF (PyPDF)
│   ├── Procesador Word (docx2txt)
│   ├── Manejador Excel (openpyxl)
│   └── Parser CSV (pandas)
├── Procesamiento de Texto
│   ├── Divisor de Texto Inteligente
│   ├── Optimización de Chunks
│   └── Extracción de Metadatos
├── Almacén Vectorial (ChromaDB)
│   ├── Embeddings de Google
│   ├── Búsqueda por Similitud
│   └── Capa de Persistencia
├── Framework de Agentes (LangChain)
│   ├── Agente ReactJS
│   ├── Herramientas Personalizadas
│   ├── Gestión de Memoria
│   └── Manejadores de Callback
└── Interfaz de Usuario (Streamlit)
    ├── Subida de Documentos
    ├── Panel de Configuración
    ├── Interfaz de Chat
    └── Dashboard de Análisis
```

### 🔬 Modos de Agente Explicados

#### RAG Simple
Generación aumentada por recuperación básica para Q&A directo.

#### Analista de Documentos
Capacidades de análisis avanzado incluyendo:
- Resumen de documentos
- Análisis estadístico
- Insights de contenido

#### Agente Multi-Herramienta
Procesamiento integral de documentos con:
- Capacidades de búsqueda
- Herramientas de análisis
- Generación de resúmenes
- Análisis cruzado de documentos

#### Asistente de Investigación
Características de investigación mejoradas:
- Análisis profundo de documentos
- Estudios comparativos
- Identificación de tendencias
- Insights de investigación

### 🚀 Despliegue

#### Despliegue en Railway
Este proyecto está configurado para fácil despliegue en Railway:

```bash
railway up
```

La configuración `railway.json` maneja:
- Sistema de construcción Nixpacks
- Comando de inicio de Streamlit
- Gestión de réplicas

#### Despliegue con Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8501

CMD ["streamlit", "run", "streamlit_app.py"]
```

### 📊 Características de Rendimiento

- **Procesamiento Optimizado de Documentos**: La carga por chunks previene problemas de memoria
- **Procesamiento por Lotes**: Tamaños de lote configurables para conjuntos grandes de documentos
- **Embeddings Eficientes**: Modelo text-embedding-004 de Google
- **Caché Inteligente**: Sistema de caché basado en hash de documentos
- **Gestión de Memoria**: Limpieza automática y recolección de basura

### 🔒 Seguridad y Privacidad

- **Seguridad de Clave API**: Manejo seguro de claves con secretos de Streamlit
- **Procesamiento Local**: Documentos procesados localmente, no enviados a servicios externos
- **Archivos Temporales**: Limpieza automática de archivos subidos
- **Protección de Memoria**: Aislamiento de datos basado en sesión

---

## 🤝 Contribuir / Contributing

1. Fork el repositorio / Fork the repository
2. Crear una rama de característica / Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit tus cambios / Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push a la rama / Push to the branch (`git push origin feature/amazing-feature`)
5. Abrir un Pull Request / Open a Pull Request

## 📝 Licencia / License

Este proyecto está licenciado bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙋‍♂️ Soporte / Support

- **Issues**: Reporta bugs o solicita características a través de GitHub Issues
- **Discussions**: Únete a la conversación en GitHub Discussions
- **Documentation**: Consulta la wiki para guías detalladas

- **Issues**: Report bugs or request features through GitHub Issues
- **Discussions**: Join the conversation in GitHub Discussions
- **Documentation**: Check the wiki for detailed guides

## 🔗 Enlaces / Links

- [LangChain Documentation](https://python.langchain.com/)
- [Google AI Documentation](https://ai.google.dev/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [ChromaDB Documentation](https://docs.trychroma.com/)

## 📈 Hoja de Ruta / Roadmap

- [ ] Soporte para formatos de archivo adicionales (TXT, MD, RTF) / Support for additional file formats (TXT, MD, RTF)
- [ ] Soporte multi-idioma para documentos / Multi-language document support
- [ ] Herramientas de visualización avanzadas / Advanced visualization tools
- [ ] Creación de endpoints API / API endpoint creation
- [ ] Autenticación empresarial / Enterprise authentication
- [ ] Modelos de embedding personalizados / Custom embedding models
- [ ] Características de colaboración en tiempo real / Real-time collaboration features
