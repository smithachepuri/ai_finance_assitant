

import os
from typing import List, Dict

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma.vectorstores import Chroma

from config.settings import OPENAI_API_KEY






# Where knowledge base text files are
KNOWLEDGE_BASE_ROOT = "knowledge_base"

# Where to store the Chroma database
CHROMA_PERSIST_DIR = "./vector_db_chroma"

def load_txt_files(root_dir: str) -> List[Dict]:
    docs = []
    for folder, _, files in os.walk(root_dir):
        for file in files:
            if file.lower().endswith(".txt"):
                path = os.path.join(folder, file)
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    raw_text = f.read()

                lines = raw_text.splitlines()
                metadata = {}
                body_start = 0

                for i, line in enumerate(lines):
                    if ":" in line and i < 6:
                        key, value = line.split(":", 1)
                        metadata[key.strip().lower().replace(" ", "_")] = value.strip()
                    else:
                        body_start = i
                        break

                body = "\n".join(lines[body_start:]).strip()

                docs.append({
                    "text": body,
                    "metadata": {
                        "title": metadata.get("title", ""),
                        "source": metadata.get("source", ""),
                        "category": metadata.get("category", ""),
                        "published_date": metadata.get("published_date", ""),
                        "source_url": metadata.get("source", "").split(" ")[0]
                    }
                })
    return docs

def build_chroma_index():
    print("Loading text files from knowledge base…")
    docs = load_txt_files(KNOWLEDGE_BASE_ROOT)
    print(f"Loaded {len(docs)} documents from {KNOWLEDGE_BASE_ROOT}")

    if not docs:
        print("No docs found.")
        return

    # Create splitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    all_texts, all_meta = [], []
    for d in docs:
        chunks = text_splitter.split_text(d["text"])
        for chunk in chunks:
            all_texts.append(chunk)
            all_meta.append(d["metadata"])

    print(f"Total chunks created: {len(all_texts)}")

    # Embeddings
    embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)

    # Create vectorstore (with persistence)
    vectordb = Chroma.from_texts(
        all_texts,
        embeddings,
        metadatas=all_meta,
        persist_directory=CHROMA_PERSIST_DIR
    )

    print(f"Chroma index built at: {CHROMA_PERSIST_DIR}")

if __name__ == "__main__":
    build_chroma_index()
