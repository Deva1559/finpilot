import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore
from app.core.config import settings

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model="models/embedding-001",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )

def init_pinecone():
    api_key = settings.PINECONE_API_KEY if settings.PINECONE_API_KEY else os.environ.get("PINECONE_API_KEY", "mock-key")
    if api_key != "mock-key":
        pc = Pinecone(api_key=api_key)
        index_name = "finpilot-reports"
        # In a real scenario, you'd check if index exists and create it if not
        return pc.Index(index_name)
    return None

def process_and_store_pdf(file_path: str, ticker: str):
    """
    1. Load PDF
    2. Chunk Text
    3. Embed and Store in Pinecone
    """
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    docs = text_splitter.split_documents(documents)
    
    # Add metadata to chunks
    for doc in docs:
        doc.metadata["ticker"] = ticker
        
    embeddings = get_embeddings()
    pc_index = init_pinecone()
    
    if pc_index:
        PineconeVectorStore.from_documents(
            docs, 
            embeddings, 
            index_name="finpilot-reports",
            namespace=ticker
        )
        return {"status": "success", "chunks": len(docs)}
    else:
        return {"status": "mock_success", "chunks": len(docs), "message": "Pinecone API Key not set."}

def retrieve_context(query: str, ticker: str, k=5):
    """
    Retrieve top K chunks for a given query and ticker
    """
    embeddings = get_embeddings()
    pc_index = init_pinecone()
    
    if pc_index:
        vectorstore = PineconeVectorStore(
            index=pc_index,
            embedding=embeddings,
            namespace=ticker
        )
        docs = vectorstore.similarity_search(query, k=k)
        return [doc.page_content for doc in docs]
    else:
        return ["Mock retrieved context. Pinecone not configured."]
