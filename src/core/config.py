"""
Configuration management module for TARViLeg using Pydantic Settings and YAML.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
import yaml
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from src.core.exceptions import ConfigurationError
from src.core.logger import logger

# Load .env file automatically
load_dotenv()


class ProjectConfig(BaseModel):
    name: str = "TARViLeg"
    version: str = "1.0.0"
    description: str = "Time-Aware Retrieval for Vietnamese Legal Documents"


class DataConfig(BaseModel):
    raw_data_path: str = "data/sample/sample_law.json"
    processed_dir: str = "data/processed"
    encoding: str = "utf-8"


class BM25Config(BaseModel):
    k1: float = 1.5
    b: float = 0.75
    delta: float = 0.25
    algorithm: str = "bm25+"


class IndexingConfig(BaseModel):
    storage_dir: str = "storage/bm25_index"
    index_filename: str = "legal_bm25.index"
    bm25: BM25Config = Field(default_factory=BM25Config)


class RetrievalConfig(BaseModel):
    top_k: int = 5
    candidate_pool_size: int = 30
    enable_temporal_reranking: bool = True
    min_score_threshold: float = 0.0


class LoggingConfig(BaseModel):
    level: str = "INFO"
    log_to_file: bool = True
    log_file_path: str = "storage/tarvileg.log"


class GeneratorConfig(BaseModel):
    provider: str = "google_genai"
    model_name: str = "models/gemma-4-26b-a4b-it"
    temperature: float = 0.2
    top_p: float = 0.95
    top_k: int = 64
    max_output_tokens: int = 8192
    system_instruction: str = ""


class ValidityWeightsConfig(BaseModel):
    active_match: float = 1.0
    future_law: float = 0.1
    expired_law: float = 0.2
    unknown_validity: float = 0.5


class TemporalConfig(BaseModel):
    default_strategy: str = "hybrid"
    alpha_bm25_weight: float = 0.70
    beta_temporal_weight: float = 0.30
    validity_weights: ValidityWeightsConfig = Field(default_factory=ValidityWeightsConfig)
    current_law_recency_boost: float = 0.15
    fallback_to_current_date: bool = True


class AppSettings(BaseModel):
    """
    Unified Application Settings loaded from YAML files and environment variables.
    """
    # API Keys & Secrets from ENV
    google_api_key: Optional[str] = Field(default=None)

    # Sub-configurations
    project: ProjectConfig = Field(default_factory=ProjectConfig)
    data: DataConfig = Field(default_factory=DataConfig)
    indexing: IndexingConfig = Field(default_factory=IndexingConfig)
    retrieval: RetrievalConfig = Field(default_factory=RetrievalConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    generator: GeneratorConfig = Field(default_factory=GeneratorConfig)
    temporal: TemporalConfig = Field(default_factory=TemporalConfig)

    @classmethod
    def load_from_yaml(
        cls,
        base_yaml_path: str = "configs/base.yaml",
        gemma_yaml_path: str = "configs/gemma.yaml",
        temporal_yaml_path: str = "configs/temporal.yaml"
    ) -> "AppSettings":
        """
        Merge YAML configurations and instantiate the AppSettings object.
        """
        merged_dict: Dict[str, Any] = {}

        for file_path in [base_yaml_path, gemma_yaml_path, temporal_yaml_path]:
            path = Path(file_path)
            if path.exists():
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        yaml_content = yaml.safe_load(f)
                        if isinstance(yaml_content, dict):
                            merged_dict.update(yaml_content)
                except Exception as e:
                    logger.warning(f"Could not load config file {file_path}: {e}")

        # Environment variable overrides
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            merged_dict["google_api_key"] = api_key

        return cls(**merged_dict)


# Global settings instance
try:
    settings = AppSettings.load_from_yaml()
except Exception as e:
    logger.warning(f"Initializing fallback settings due to: {e}")
    settings = AppSettings()
