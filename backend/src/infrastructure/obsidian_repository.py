import os
import datetime
from typing import List
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma

class ObsidianRepository:
    def __init__(self, vault_path: str, embeddings_instance):
        self.vault_path = os.path.abspath(vault_path)
        self.vector_db_path = os.path.join(self.vault_path, ".vector_db")
        self._vectorstore = None
        self.embeddings = embeddings_instance

    def sync_vector_db(self, extra_docs: List[str] = None):
        """Sincroniza las notas de Markdown y documentos extra con la base de datos vectorial."""
        all_chunks = []

        # 1. Cargar desde Obsidian
        if os.path.exists(self.vault_path):
            try:
                loader = DirectoryLoader(
                    self.vault_path, 
                    glob="**/*.md", 
                    loader_cls=TextLoader,
                    loader_kwargs={'encoding': 'utf-8'}
                )
                documents = loader.load()
                if documents:
                    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
                    all_chunks.extend(text_splitter.split_documents(documents))
            except Exception as e:
                print(f"Error cargando Obsidian: {e}")

        # 2. Cargar documentos extra (Excel masticado)
        if extra_docs:
            from langchain_core.documents import Document
            all_chunks.extend([Document(page_content=d) for d in extra_docs])

        if not all_chunks:
            return

        try:
            self._vectorstore = Chroma.from_documents(
                documents=all_chunks,
                embedding=self.embeddings,
                persist_directory=self.vector_db_path
            )
        except Exception as e:
            print(f"Error sincronizando Vector DB: {e}")

    def get_relevant_context(self, query: str, k: int = 3) -> str:
        """Busca el contexto más relevante para una consulta."""
        if self._vectorstore is None:
            self.sync_vector_db()
        
        if self._vectorstore:
            docs = self._vectorstore.similarity_search(query, k=k)
            return "\n\n".join([doc.page_content for doc in docs])
        return "No se encontraron documentos relevantes."

    def save_milestone(self, title: str, content: str):
        milestones_path = os.path.join(self.vault_path, "milestones")
        os.makedirs(milestones_path, exist_ok=True)
        
        safe_title = "".join([c for c in title if c.isalnum() or c in (' ', '_')]).rstrip()
        file_name = f"{safe_title.replace(' ', '_')}.md"
        full_path = os.path.join(milestones_path, file_name)
        
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(f"# Milestone: {title}\n\n")
            f.write(f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(content)
        
        self.sync_vector_db()
