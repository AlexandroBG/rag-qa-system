import os
import tempfile
import time
import hashlib
import re
import uuid
import streamlit as st
import pandas as pd
import openpyxl
import docx2txt
import json

from langchain.prompts import PromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_chroma import Chroma
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Agent imports
from langchain.agents import create_react_agent, AgentExecutor, Tool
from langchain.agents.react.base import DocstoreExplorer
from langchain import hub
from langchain.memory import ConversationBufferMemory
from langchain.tools import BaseTool, tool
from langchain.callbacks.base import BaseCallbackHandler
from typing import Any, Dict, List, Optional
from pydantic import Field

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(
    page_title="RAG Q&A System with Agents",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Intelligent RAG Q&A with LangChain Agents")
st.markdown("Upload your documents and ask questions! **Enhanced with intelligent agents**")

# --- CALLBACK HANDLER PARA STREAMLIT ---
class StreamlitCallbackHandler(BaseCallbackHandler):
    def __init__(self, container):
        self.container = container
        self.text = ""

    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        self.container.write("🤔 Agent is thinking...")

    def on_tool_start(self, serialized: Dict[str, Any], input_str: str, **kwargs) -> None:
        tool_name = serialized.get("name", "Unknown")
        self.container.write(f"🔧 Using tool: **{tool_name}**")

    def on_tool_end(self, output: str, **kwargs) -> None:
        self.container.write("✅ Tool completed")

    def on_agent_action(self, action, **kwargs):
        self.container.write(f"🎯 Agent Action: {action.tool}")

# --- SIDEBAR CONFIGURACIÓN ---
with st.sidebar:
    st.header("🔧 Configuration")
    google_api_key = st.text_input("Google API Key", type="password", help="Enter your Google Gemini API key")

    st.header("🤖 Agent Settings")
    agent_mode = st.selectbox(
        "Select Agent Mode",
        ["Simple RAG", "Document Analyst", "Multi-Tool Agent", "Research Assistant"]
    )

    enable_memory = st.checkbox("Enable Conversation Memory", value=True)
    max_iterations = st.slider("Max Agent Iterations", 1, 10, 5)

    st.header("⚙️ Advanced Settings")
    chunk_size = st.slider("Chunk Size", 500, 2000, 1000)
    chunk_overlap = st.slider("Chunk Overlap", 50, 300, 100)
    max_chunks = st.slider("Max Chunks per Document", 5, 100, 50)
    batch_size = st.slider("Batch Size", 1, 20, 10)
    batch_delay = st.slider("Delay between batches (seconds)", 3, 60, 3)

    st.header("📁 Document Upload")
    source_docs = st.file_uploader(
        "Upload your documents",
        type=["pdf","docx","doc","csv","xlsx"],
        accept_multiple_files=True
    )

if google_api_key:
    os.environ["GOOGLE_API_KEY"] = google_api_key

# --- SESSION STATE ---
if 'retriever' not in st.session_state:
    st.session_state.retriever = None
if 'loaded_docs' not in st.session_state:
    st.session_state.loaded_docs = None
if 'doc_hash' not in st.session_state:
    st.session_state.doc_hash = None
if 'vectorstore' not in st.session_state:
    st.session_state.vectorstore = None
if 'agent_memory' not in st.session_state:
    st.session_state.agent_memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

# --- UTILIDADES ---
def create_docs_hash(uploaded_files, chunk_size, chunk_overlap):
    hash_content = f"{chunk_size}_{chunk_overlap}_"
    for doc in uploaded_files:
        hash_content += f"{doc.name}_{doc.size}_"
    return hashlib.md5(hash_content.encode()).hexdigest()

def smart_text_splitter(text, chunk_size=1000, chunk_overlap=100):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ".", "!", "?", ";", " ", ""]
    )
    return splitter.split_text(text)

# --- CUSTOM TOOLS FUNCTIONS ---
def create_document_search_tool(retriever):
    @tool
    def document_search(query: str) -> str:
        """Search through uploaded documents to find relevant information. Use this when you need to find specific information from the uploaded documents."""
        if not retriever:
            return "No documents have been uploaded yet."

        try:
            docs = retriever.get_relevant_documents(query)
            if not docs:
                return "No relevant information found in the documents."

            result = "Found relevant information:\n\n"
            for i, doc in enumerate(docs[:3]):  # Top 3 results
                source = doc.metadata.get("source", "Unknown")
                content = doc.page_content[:300] + "..." if len(doc.page_content) > 300 else doc.page_content
                result += f"**Source {i+1}: {source}**\n{content}\n\n"

            return result
        except Exception as e:
            return f"Error searching documents: {str(e)}"

    return document_search

def create_document_summary_tool(loaded_docs):
    @tool
    def document_summary(query: str) -> str:
        """Get a summary of all uploaded documents including their types, sources, and key statistics."""
        if not loaded_docs:
            return "No documents have been uploaded."

        summary = f"Document Collection Summary:\n"
        summary += f"Total documents: {len(loaded_docs)}\n\n"

        # Group by source
        sources = {}
        doc_types = {}

        for doc in loaded_docs:
            source = doc.metadata.get("source", "Unknown")
            doc_type = doc.metadata.get("type", "Unknown")

            sources[source] = sources.get(source, 0) + 1
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1

        summary += "Sources:\n"
        for source, count in sources.items():
            summary += f"- {source}: {count} chunks\n"

        summary += "\nDocument types:\n"
        for doc_type, count in doc_types.items():
            summary += f"- {doc_type}: {count} chunks\n"

        return summary

    return document_summary

def create_analytics_tool(loaded_docs):
    @tool
    def document_analytics(query: str) -> str:
        """Perform analytics on the uploaded documents such as word count, most common terms, etc."""
        if not loaded_docs:
            return "No documents available for analysis."

        total_words = 0
        total_chars = 0
        word_freq = {}

        for doc in loaded_docs:
            content = doc.page_content.lower()
            words = re.findall(r'\w+', content)
            total_words += len(words)
            total_chars += len(content)

            for word in words:
                if len(word) > 3:  # Only count words longer than 3 chars
                    word_freq[word] = word_freq.get(word, 0) + 1

        # Top 10 most common words
        top_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:10]

        analytics = f"Document Analytics:\n"
        analytics += f"Total words: {total_words:,}\n"
        analytics += f"Total characters: {total_chars:,}\n"
        analytics += f"Average words per document: {total_words/len(loaded_docs):.1f}\n\n"
        analytics += "Top 10 most frequent words:\n"

        for word, freq in top_words:
            analytics += f"- {word}: {freq} occurrences\n"

        return analytics

    return document_analytics

# --- LOADERS (same as before) ---
def load_pdf_optimized(path, filename, max_chunks=50):
    try:
        loader = PyPDFLoader(path)
        pages = loader.load_and_split()
        documents = []
        for page in pages[:max_chunks]:
            if len(page.page_content) > chunk_size * 2:
                chunks = smart_text_splitter(page.page_content, chunk_size, chunk_overlap)
                for i, chunk in enumerate(chunks):
                    if i >= max_chunks:
                        break
                    if chunk.strip():
                        documents.append(Document(
                            page_content=chunk,
                            metadata={
                                "source": filename,
                                "page": page.metadata.get("page", 0),
                                "chunk": i,
                                "type": "pdf"
                            }
                        ))
            else:
                page.metadata["source"] = filename
                page.metadata["type"] = "pdf"
                documents.append(page)
        return documents
    except Exception as e:
        st.error(f"Error loading PDF {filename}: {e}")
        return []

def load_word_optimized(path, filename, max_chunks=50):
    try:
        text = ""
        ext = filename.split(".")[-1].lower()

        if ext == "docx":
            text = docx2txt.process(path)

        if ext == "doc" and not text.strip():
            try:
                import subprocess
                result = subprocess.run(['antiword', path], capture_output=True, text=True)
                if result.returncode == 0:
                    text = result.stdout
            except:
                st.warning(f"Could not process .doc file {filename}. Please convert to .docx")
                return []

        if not text.strip():
            st.warning(f"Could not extract text from {filename}")
            return []

        chunks = smart_text_splitter(text, chunk_size, chunk_overlap)
        documents = []
        for i, chunk in enumerate(chunks[:max_chunks]):
            if chunk.strip():
                documents.append(Document(
                    page_content=chunk,
                    metadata={
                        "source": filename,
                        "chunk": i,
                        "type": f"word_{ext}"
                    }
                ))
        return documents
    except Exception as e:
        st.error(f"Error loading Word file {filename}: {e}")
        return []

def load_excel_optimized(path, filename, max_chunks=50):
    try:
        wb = openpyxl.load_workbook(path, data_only=True)
        documents = []
        chunk_count = 0

        for sheet in wb.worksheets:
            if chunk_count >= max_chunks:
                break

            rows = []
            for row in sheet.iter_rows(values_only=True):
                row_data = [str(cell) if cell is not None else "" for cell in row]
                if any(cell.strip() for cell in row_data):
                    rows.append(" | ".join(row_data))

            if rows:
                content = "\n".join(rows)
                chunks = smart_text_splitter(content, chunk_size, chunk_overlap)
                for i, chunk in enumerate(chunks[:max_chunks]):
                    if chunk.strip() and chunk_count < max_chunks:
                        documents.append(Document(
                            page_content=chunk,
                            metadata={
                                "source": filename,
                                "sheet": sheet.title,
                                "chunk": i,
                                "type": "excel"
                            }
                        ))
                        chunk_count += 1
        return documents
    except Exception as e:
        st.error(f"Error loading Excel {filename}: {e}")
        return []

def load_csv_optimized(path, filename, max_chunks=50):
    try:
        df = pd.read_csv(path, encoding="utf-8", on_bad_lines="skip")
        if len(df) > 1000:
            df = df.head(1000)

        headers = " | ".join(df.columns.tolist())
        documents = []
        rows_per_chunk = max(1, len(df) // max_chunks)

        for i in range(0, len(df), rows_per_chunk):
            chunk_df = df.iloc[i:i+rows_per_chunk]
            rows_text = [" | ".join([str(v) for v in row.values]) for _, row in chunk_df.iterrows()]
            chunk_content = f"Headers: {headers}\n" + "\n".join(rows_text)
            documents.append(Document(
                page_content=chunk_content,
                metadata={
                    "source": filename,
                    "chunk": len(documents),
                    "type": "csv"
                }
            ))
        return documents
    except Exception as e:
        st.error(f"Error loading CSV {filename}: {e}")
        return []

# --- PROCESO DE DOCUMENTOS ---
def process_documents_optimized(uploaded_files, max_chunks=50):
    all_documents = []
    progress_bar = st.progress(0)
    status_text = st.empty()

    for i, uploaded_file in enumerate(uploaded_files):
        filename = uploaded_file.name
        ext = filename.split(".")[-1].lower()
        status_text.text(f"Processing {filename}...")

        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{ext}") as tmp_file:
            tmp_file.write(uploaded_file.read())
            tmp_path = tmp_file.name

        try:
            if ext == "pdf":
                docs = load_pdf_optimized(tmp_path, filename, max_chunks)
            elif ext in ["doc", "docx"]:
                docs = load_word_optimized(tmp_path, filename, max_chunks)
            elif ext == "xlsx":
                docs = load_excel_optimized(tmp_path, filename, max_chunks)
            elif ext == "csv":
                docs = load_csv_optimized(tmp_path, filename, max_chunks)
            else:
                docs = []
                st.warning(f"Unsupported file type: {ext}")

            all_documents.extend(docs)

        except Exception as e:
            st.error(f"Error processing {filename}: {e}")
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

        progress_bar.progress((i+1)/len(uploaded_files))

    progress_bar.empty()
    status_text.empty()
    return all_documents

def create_embeddings(documents, batch_size=3, delay=3):
    try:
        embeddings = GoogleGenerativeAIEmbeddings(
            model="models/text-embedding-004",
            task_type="retrieval_document"
        )
        persist_dir = f"./chroma_db_{str(uuid.uuid4())[:8]}"
        vectorstore = Chroma.from_documents(
            documents,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_name="documents"
        )
        return vectorstore
    except Exception as e:
        st.error(f"Error creating embeddings: {e}")
        return None

# --- AGENT CREATION ---
def create_agent(llm, tools, agent_mode, memory=None):
    if agent_mode == "Simple RAG":
        prompt = hub.pull("hwchase17/react")
    else:
        prompt = PromptTemplate.from_template("""
        You are an intelligent document analysis assistant. You have access to several tools to help analyze and search through documents.

        Available tools: {tools}

        Use the following format:

        Question: the input question you must answer
        Thought: you should always think about what to do
        Action: the action to take, should be one of [{tool_names}]
        Action Input: the input to the action
        Observation: the result of the action
        ... (this Thought/Action/Action Input/Observation can repeat N times)
        Thought: I now know the final answer
        Final Answer: the final answer to the original input question

        Question: {input}
        {agent_scratchpad}
        """)

    agent = create_react_agent(llm, tools, prompt)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        max_iterations=max_iterations,
        verbose=True,
        handle_parsing_errors=True,
        memory=memory if enable_memory else None
    )

    return agent_executor

# --- INTERFAZ PRINCIPAL ---
st.header("❓ Ask a Question to the Agent")
query = st.text_input("Enter your question here:")

# Botones
col1, col2, col3 = st.columns(3)
with col1:
    submit = st.button("🤖 Ask Agent")
with col2:
    clear_memory = st.button("🧹 Clear Memory")
with col3:
    show_stats = st.button("📊 Show Stats")

if clear_memory:
    st.session_state.agent_memory.clear()
    st.success("Memory cleared!")

if submit:
    if not google_api_key:
        st.error("Please provide Google API Key in sidebar.")
    elif not source_docs:
        st.error("Please upload documents first.")
    elif not query.strip():
        st.error("Please enter a question.")
    else:
        # Create callback handler container
        callback_container = st.empty()

        with st.spinner("Agent is working..."):
            try:
                current_hash = create_docs_hash(source_docs, chunk_size, chunk_overlap)
                need_reprocess = (st.session_state.doc_hash != current_hash or
                                st.session_state.retriever is None)

                if need_reprocess:
                    st.info("Processing documents and creating vectorstore...")
                    loaded_docs = process_documents_optimized(source_docs, max_chunks)

                    if not loaded_docs:
                        st.error("No documents could be processed successfully.")
                    else:
                        st.session_state.loaded_docs = loaded_docs
                        vectorstore = create_embeddings(loaded_docs, batch_size, batch_delay)

                        if vectorstore:
                            st.session_state.vectorstore = vectorstore
                            st.session_state.retriever = vectorstore.as_retriever(
                                search_type="similarity",
                                search_kwargs={"k": 5}
                            )
                            st.session_state.doc_hash = current_hash
                            st.success("✅ Documents processed and vectorstore ready!")

                if st.session_state.retriever and st.session_state.loaded_docs:
                    # Initialize LLM
                    llm = ChatGoogleGenerativeAI(
                        model="gemini-1.5-flash",
                        temperature=0.1,
                        max_tokens=2048
                    )

                    # Create tools based on agent mode
                    tools = []

                    if agent_mode in ["Simple RAG", "Document Analyst", "Multi-Tool Agent", "Research Assistant"]:
                        tools.append(create_document_search_tool(st.session_state.retriever))

                    if agent_mode in ["Document Analyst", "Multi-Tool Agent", "Research Assistant"]:
                        tools.append(create_document_summary_tool(st.session_state.loaded_docs))
                        tools.append(create_analytics_tool(st.session_state.loaded_docs))

                    # Create callback handler
                    callback_handler = StreamlitCallbackHandler(callback_container)

                    # Create agent
                    agent_executor = create_agent(
                        llm,
                        tools,
                        agent_mode,
                        st.session_state.agent_memory if enable_memory else None
                    )

                    # Execute agent
                    response = agent_executor.invoke(
                        {"input": query},
                        callbacks=[callback_handler]
                    )

                    # Clear callback container
                    callback_container.empty()

                    # Display response
                    st.markdown("### 🤖 Agent Response:")
                    st.write(response["output"])

                else:
                    st.error("Failed to create retriever. Please check your documents and try again.")

            except Exception as e:
                st.error(f"An error occurred: {str(e)}")
                callback_container.empty()

# --- MOSTRAR ESTADÍSTICAS ---
if show_stats and st.session_state.loaded_docs:
    st.markdown("### 📊 Document Statistics")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Total Documents:** {len(st.session_state.loaded_docs)}")

        # Document types
        doc_types = {}
        for doc in st.session_state.loaded_docs:
            doc_type = doc.metadata.get("type", "Unknown")
            doc_types[doc_type] = doc_types.get(doc_type, 0) + 1

        st.write("**Document Types:**")
        for doc_type, count in doc_types.items():
            st.write(f"- {doc_type}: {count}")

    with col2:
        # Sources
        sources = {}
        for doc in st.session_state.loaded_docs:
            source = doc.metadata.get("source", "Unknown")
            sources[source] = sources.get(source, 0) + 1

        st.write("**Sources:**")
        for source, count in sources.items():
            st.write(f"- {source}: {count} chunks")

# --- CONVERSACIÓN HISTORY ---
if enable_memory and hasattr(st.session_state.agent_memory, 'chat_memory'):
    if st.session_state.agent_memory.chat_memory.messages:
        with st.expander("💬 Conversation History"):
            messages = st.session_state.agent_memory.chat_memory.messages
            for i, message in enumerate(messages[-10:]):  # Show last 10 messages
                role = "🧑‍💼 Human" if message.type == "human" else "🤖 Assistant"
                st.write(f"**{role}:** {message.content}")
