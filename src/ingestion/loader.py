"""
Document loader module for ingesting Vietnamese legal corpora (JSON / JSONL).
"""

import json
from pathlib import Path
from typing import List, Union
from src.core.exceptions import DocumentLoadError
from src.core.logger import logger
from src.schemas.document import LegalChunk, LegalMetadata


class LegalDocumentLoader:
    """
    Robust loader for Vietnamese legal documents and structured JSON datasets.
    """

    def __init__(self, encoding: str = "utf-8"):
        self.encoding = encoding

    def load_json(self, file_path: Union[str, Path]) -> List[LegalChunk]:
        """
        Load a JSON file containing a list of legal chunks and validate against schema.
        """
        path = Path(file_path)
        if not path.exists():
            raise DocumentLoadError(f"Data file does not exist at: {path.resolve()}")

        logger.info(f"Loading legal dataset from: [cyan]{path.resolve()}[/cyan]")

        try:
            with open(path, "r", encoding=self.encoding) as f:
                raw_data = json.load(f)
        except Exception as e:
            raise DocumentLoadError(f"Failed to read/parse JSON from {path}: {e}")

        if not isinstance(raw_data, list):
            raise DocumentLoadError(f"Expected a list of chunks in {path}, got {type(raw_data)}")

        chunks: List[LegalChunk] = []
        for idx, item in enumerate(raw_data):
            try:
                # Handle raw dict or pre-structured chunk
                if isinstance(item, dict):
                    metadata_dict = item.get("metadata", {})
                    # If metadata is flat in item, extract relevant fields
                    metadata = LegalMetadata(**metadata_dict) if isinstance(metadata_dict, dict) else LegalMetadata()
                    
                    chunk = LegalChunk(
                        chunk_id=item.get("chunk_id", idx),
                        node_type=item.get("node_type", "article"),
                        text=item.get("text", ""),
                        metadata=metadata,
                        retrieval_text=item.get("retrieval_text")
                    )
                    chunks.append(chunk)
            except Exception as item_err:
                logger.warning(f"Skipping invalid chunk at index {idx}: {item_err}")

        logger.info(f"Successfully loaded and validated [green]{len(chunks):,}[/green] legal chunks.")
        return chunks

    def load_jsonl(self, file_path: Union[str, Path]) -> List[LegalChunk]:
        """
        Load a JSONL (JSON Lines) file.
        """
        path = Path(file_path)
        if not path.exists():
            raise DocumentLoadError(f"Data file does not exist at: {path.resolve()}")

        chunks: List[LegalChunk] = []
        with open(path, "r", encoding=self.encoding) as f:
            for idx, line in enumerate(f):
                line = line.strip()
                if not line:
                    continue
                try:
                    item = json.loads(line)
                    metadata_dict = item.get("metadata", {})
                    metadata = LegalMetadata(**metadata_dict) if isinstance(metadata_dict, dict) else LegalMetadata()
                    chunk = LegalChunk(
                        chunk_id=item.get("chunk_id", idx),
                        node_type=item.get("node_type", "article"),
                        text=item.get("text", ""),
                        metadata=metadata,
                        retrieval_text=item.get("retrieval_text")
                    )
                    chunks.append(chunk)
                except Exception as e:
                    logger.warning(f"Error parsing JSONL line {idx}: {e}")

        logger.info(f"Loaded {len(chunks):,} chunks from JSONL: {path}")
        return chunks
