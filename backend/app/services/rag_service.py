import os
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import uuid

from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain.docstore.document import Document

from app.config import settings

class LLMProvider(ABC):
    @abstractmethod
    def generate_question(self, context: str) -> str:
        pass

    @abstractmethod
    def validate_answer(self, question: str, user_answer: str, context: str) -> bool:
        pass

    @abstractmethod
    def generate_summary(self, metrics: Dict[str, Any], content_summary: str) -> str:
        pass

class GeminiProvider(LLMProvider):
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=settings.GEMINI_API_KEY
        )

    def generate_question(self, context: str) -> str:
        prompt = f"Based on the following study material, generate one short, challenging multiple-choice question to verify the student's understanding. Provide the question and the correct answer only.\n\nContext: {context}"
        response = self.llm.invoke(prompt)
        return response.content

    def validate_answer(self, question: str, user_answer: str, context: str) -> bool:
        prompt = f"Question: {question}\nUser Answer: {user_answer}\nContext: {context}\n\nIs the user answer correct based on the context? Answer with 'YES' or 'NO' and a brief explanation."
        response = self.llm.invoke(prompt)
        return "YES" in response.content.upper()

    def generate_summary(self, metrics: Dict[str, Any], content_summary: str) -> str:
        prompt = f"Generate a session report for a student. \nMetrics: {metrics}\nStudy Content Summary: {content_summary}\nFocus on correlating focus drops with specific topics."
        response = self.llm.invoke(prompt)
        return response.content

class RAGManager:
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        # Default to Gemini, can be swapped
        self.provider: LLMProvider = GeminiProvider()
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=settings.GEMINI_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=100
        )

    async def ingest_content(self, session_id: str, content: str):
        """Indexes content in an ephemeral in-memory FAISS store."""
        docs = [Document(page_content=content)]
        split_docs = self.text_splitter.split_documents(docs)
        
        vectorstore = FAISS.from_documents(split_docs, self.embeddings)
        
        self.sessions[session_id] = {
            "vectorstore": vectorstore,
            "raw_content": content # Keeping raw for summary generation
        }

    async def get_challenge(self, session_id: str) -> Optional[Dict[str, str]]:
        if session_id not in self.sessions:
            return None
        
        # Retrieve random relevant context for a question
        vs = self.sessions[session_id]["vectorstore"]
        # Just getting the top chunk for now as a challenge context
        docs = vs.similarity_search("", k=1) 
        if not docs:
            return None
            
        context = docs[0].page_content
        question_data = self.provider.generate_question(context)
        
        return {
            "question": question_data,
            "context_slice": context
        }

    async def verify_challenge(self, session_id: str, question: str, user_answer: str, context: str) -> bool:
        return self.provider.validate_answer(question, user_answer, context)

    def wipe_session(self, session_id: str):
        """Immediately destroys the in-memory knowledge base for a session."""
        if session_id in self.sessions:
            del self.sessions[session_id]
            print(f"RAG Knowledge Base for session {session_id} destroyed.")

# Global instance
rag_engine = RAGManager()
