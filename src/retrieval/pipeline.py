"""
Unified Retrieval Pipeline and Factory for TARViLeg.
"""

from pathlib import Path
from typing import List, Optional, Union

from src.core.config import AppSettings, settings
from src.core.exceptions import IndexNotFoundError
from src.core.logger import logger
from src.indexing.bm25 import BM25Index
from src.ingestion.legal_parser import LegalDocumentParser
from src.ingestion.loader import LegalDocumentLoader
from src.retrieval.base import BaseRetriever
from src.retrieval.sparse_retriever import SparseRetriever
from src.retrieval.temporal_retriever import TemporalRetriever
from src.schemas.document import LegalChunk


class RetrievalPipeline:
    """
    High-level orchestrator for legal document indexing and retrieval.
    """

    def __init__(self, config: Optional[AppSettings] = None):
        self.config = config or settings
        self.loader = LegalDocumentLoader(encoding=self.config.data.encoding)
        self.parser = LegalDocumentParser()
        self.documents: List[LegalChunk] = []
        self.index: Optional[BM25Index] = None
        self.retriever: Optional[BaseRetriever] = None

    def initialize_from_data(
        self,
        data_path: Optional[Union[str, Path]] = None,
        force_rebuild: bool = False,
        retriever_type: Optional[str] = "pit_temporal"
    ) -> BaseRetriever:
        """
        Initialize documents and index. Tries to load persisted index from disk first.
        If not found or force_rebuild=True, builds from data_path and saves to disk.
        """
        path_to_data = Path(data_path or self.config.data.raw_data_path)
        storage_dir = Path(self.config.indexing.storage_dir)
        index_file = self.config.indexing.index_filename

        # Step 1: Load documents
        self.documents = self.loader.load_json(path_to_data)
        self.documents = self.parser.prepare_chunks(self.documents)

        # Step 2: Initialize BM25 Index
        self.index = BM25Index(
            k1=self.config.indexing.bm25.k1,
            b=self.config.indexing.bm25.b,
            delta=self.config.indexing.bm25.delta,
            algorithm=self.config.indexing.bm25.algorithm
        )

        index_disk_path = storage_dir / index_file
        if index_disk_path.exists() and not force_rebuild:
            try:
                self.index.load(input_dir=storage_dir, filename=index_file)
            except Exception as e:
                logger.warning(f"Failed to load cached index ({e}). Rebuilding...")
                self.index.build(self.documents)
                self.index.save(output_dir=storage_dir, filename=index_file)
        else:
            self.index.build(self.documents)
            self.index.save(output_dir=storage_dir, filename=index_file)

        # Step 3: Setup Retriever based on retriever_type
        from src.retrieval.dense_retriever import DenseSemanticRetriever
        from src.retrieval.hard_filter_retriever import HardBooleanFilterRetriever
        from src.retrieval.hybrid_retriever import HybridRRFRetriever
        from src.retrieval.temporal_fusion import PointInTimeTemporalRetriever

        rtype = (retriever_type or getattr(self.config.retrieval, "retriever_type", "pit_temporal")).lower()
        dense = DenseSemanticRetriever(documents=self.documents)

        if rtype in ("pit_temporal", "tarvileg", "pit_cd"):
            self.retriever = PointInTimeTemporalRetriever(
                index=self.index,
                documents=self.documents,
                dense_retriever=dense,
                pool_size=self.config.retrieval.candidate_pool_size
            )
        elif rtype in ("hybrid", "hybrid_rrf"):
            self.retriever = HybridRRFRetriever(
                sparse_index=self.index,
                dense_retriever=dense,
                documents=self.documents
            )
        elif rtype in ("dense", "dense_semantic"):
            self.retriever = dense
        elif rtype in ("hard_filter", "strict_filter"):
            self.retriever = HardBooleanFilterRetriever(
                index=self.index,
                documents=self.documents
            )
        elif self.config.retrieval.enable_temporal_reranking:
            self.retriever = TemporalRetriever(
                index=self.index,
                documents=self.documents,
                candidate_pool_size=self.config.retrieval.candidate_pool_size
            )
        else:
            self.retriever = SparseRetriever(
                index=self.index,
                documents=self.documents
            )

        return self.retriever
