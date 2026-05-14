import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from src.models import InvoiceData

def initialize_vector_store():
    # Only initialize if it doesn't exist
    persist_directory = "./chroma_db"
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    
    if os.path.exists(persist_directory):
        vectorstore = Chroma(persist_directory=persist_directory, embedding_function=embeddings)
        return vectorstore

    loader = TextLoader("data/gst_rules.txt")
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    splits = text_splitter.split_documents(docs)

    vectorstore = Chroma.from_documents(documents=splits, embedding=embeddings, persist_directory=persist_directory)
    return vectorstore

def check_compliance(invoice: InvoiceData) -> str:
    """
    Uses RAG to fetch relevant GST rules and checks compliance of the invoice.
    """
    vectorstore = initialize_vector_store()
    retriever = vectorstore.as_retriever()
    
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0)
    
    system_prompt = (
        "You are a GST Compliance Expert."
        "Use the provided context containing GST rules to evaluate the given invoice data."
        "Determine if the invoice complies with the rules. State any violations clearly."
        "\n\nContext: {context}"
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Invoice Data:\n{input}")
    ])
    
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    rag_chain = create_retrieval_chain(retriever, question_answer_chain)
    
    # We serialize invoice to dict/json string for the LLM
    invoice_json = invoice.model_dump_json(indent=2)
    
    response = rag_chain.invoke({"input": invoice_json})
    return response["answer"]
