import os
from typing import List,Optional,Tuple
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter, RecursiveCharacterTextSplitter
def select_section(metadata: dict,headers_to_split: Optional[List[Tuple[str,str]]] = None)->str:
    headers=[label for _,label in headers_to_split ]
    section_partitions = [metadata[header] for header in headers if header in metadata]
    return '>'.join(section_partitions) if section_partitions else ""
def chunk_markdown(markdown_text: str,doc_id: int, chunk_size: int = 1000,  chunk_overlap: int = 150, headers_to_split: Optional[List[Tuple[str,str]]] = None, strip_headers: bool = False )->List[Document]:
        """Splits a Markdown string by headers first, then recursively by character count."""
        if headers_to_split is None:
            headers_to_split_on = [
                ("#", "Header 1"),
                ("##", "Header 2"),
                ("###", "Header 3"),
            ]
        markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on,
            strip_headers=strip_headers
        )
        header_splits = markdown_splitter.split_text(markdown_text)
        text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
        )
        chunks = text_splitter.split_documents(header_splits)
        for index, chunk in enumerate(chunks):
            section = select_section(chunk.metadata, headers_to_split_on)
            chunk.metadata={
                "chunk_index": index,
                "section": section,
                "doc_id": doc_id
            }
        return chunks
def chunk_markdown_file(
    file_path: str,
    doc_id:int,
    chunk_size: int = 1000,
    chunk_overlap: int = 150,
    strip_headers: bool = False,
) -> List[Document]:
    """Reads a .md file from disk and returns chunked LangChain Documents."""
    with open(file_path, "r", encoding="utf-8") as f:
        markdown_text = f.read()

    chunks = chunk_markdown(
        markdown_text=markdown_text,
        doc_id=doc_id,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        strip_headers=strip_headers,
    )
    return chunks
#Test
if __name__ == "__main__":
    sample_md = """# Installation Guide

Welcome to the setup guide. Make sure Python 3.10+ is installed before proceeding.

## Step 1: Virtual Environment
Create and activate a virtual environment to isolate your project dependencies.
Run `python -m venv venv` in your terminal.

## Step 2: Install Packages
Install the required text splitters using pip:
`pip install langchain-text-splitters`
"""

    chunks = chunk_markdown(sample_md, doc_id=1, chunk_size=150, chunk_overlap=20)

    print(f"Created {len(chunks)} chunks:\n")
    for i, chunk in enumerate(chunks, 1):
        print(f"--- Chunk {i} ---")
        print(f"Metadata: {chunk.metadata}")
        print(f"Content:\n{chunk.page_content}\n")