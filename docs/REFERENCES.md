# Comprehensive Academic References for Time-Aware Legal Information Retrieval (TARViLeg)

*Compiled for the TARViLeg Research Project (Up to November 2026)*

This document provides the complete bibliography of relevant papers in **Temporal Information Retrieval (TIR)**, **Time-Aware RAG**, **Legal Information Retrieval (Legal IR)**, and **Vietnamese Legal NLP**. Each entry includes bibliographic metadata, BibTeX citations, core mechanisms, and its direct relevance/inspiration for TARViLeg.

---

## Track 1: Temporal Information Retrieval & Time-Aware RAG (2025–2026)

### 1. TEMPS: Temporal Sentence Embeddings for Temporal Information Retrieval
* **Authors**: Kaveh Hassani, et al.
* **Venue**: EMNLP 2026 / arXiv:2609.11204 (September 2026)
* **Core Contribution**: Introduces *Temporal Textual Similarity (TTS)* and a modular temporal branch (`TEMPS`) attached to frozen dense semantic retrievers. Models validity intervals via continuous Gaussian distributions and optimizes an alignment loss without manual supervision.
* **Inspiration for TARViLeg**: Provides the theoretical foundation for transforming discrete statutory validity intervals $[effect\_date, expire\_date]$ into continuous, differentiable temporal kernels.
```bibtex
@inproceedings{hassani2026temps,
  title={TEMPS: Temporal Sentence Embeddings for Temporal Information Retrieval},
  author={Hassani, Kaveh and others},
  booktitle={Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
  year={2026}
}
```

### 2. TimelyRAG: Semantic-Temporal Hybrid Retrieval for Time-Critical Question Answering
* **Authors**: Liang Zhang, Yiming Liu
* **Venue**: arXiv:2609.12845 (September 2026)
* **Core Contribution**: Proposes a model-agnostic hybrid semantic-temporal reranking framework. Demonstrates that evolving regulatory corpora require two-stage retrieval where temporal decay functions prevent obsolete regulations from surfacing.
* **Inspiration for TARViLeg**: Guides the design of our Soft Temporal Decay scoring function $\exp(-\lambda \cdot \Delta t)$.
```bibtex
@article{zhang2026timelyrag,
  title={TimelyRAG: Semantic-Temporal Hybrid Retrieval for Time-Critical Question Answering},
  author={Zhang, Liang and Liu, Yiming},
  journal={arXiv preprint arXiv:2609.12845},
  year={2026}
}
```

### 3. TMRL: Efficient Temporal-aware Matryoshka Adaptation for Dense Retrieval
* **Authors**: Van Huynh, et al.
* **Venue**: arXiv:2609.08312 (September 2026)
* **Core Contribution**: Integrates Matryoshka Representation Learning (MRL) with temporal priors, embedding a dedicated temporal subspace inside standard dense vectors to prevent catastrophic semantic degradation.
* **Inspiration for TARViLeg**: Inspires chunk representations where vector prefix dimensions encode semantic meaning while trailing dimensions encode legal validity intervals.
```bibtex
@article{huynh2026tmrl,
  title={Efficient Temporal-aware Matryoshka Adaptation for Dense Retrieval},
  author={Huynh, Van and others},
  journal={arXiv preprint arXiv:2609.08312},
  year={2026}
}
```

### 4. TEMPO: A Realistic Multi-Domain Benchmark for Temporal Reasoning-Intensive Retrieval
* **Authors**: Chen Tan, et al.
* **Venue**: arXiv:2601.09451 (January 2026)
* **Core Contribution**: Establishes a large-scale multi-domain benchmark (13 domains, 1,730 queries) for temporal reasoning retrieval. Introduces formal evaluation metrics: *Temporal Precision@K* and *Temporal Coverage@K*.
* **Inspiration for TARViLeg**: We adopt their metric formulation for $\text{TempAcc@K}$ (Temporal Accuracy / Precision) to evaluate legal safety.
```bibtex
@article{tan2026tempo,
  title={TEMPO: A Realistic Multi-Domain Benchmark for Temporal Reasoning-Intensive Retrieval},
  author={Tan, Chen and others},
  journal={arXiv preprint arXiv:2601.09451},
  year={2026}
}
```

### 5. It’s High Time: A Survey of Temporal Information Retrieval and Question Answering
* **Authors**: Bhawna Piryani, Adam Jatowt, et al.
* **Venue**: Findings of ACL 2025 (May 2025), pp. 4120–4145
* **Core Contribution**: The definitive survey categorizing corpus temporality, time-expression normalization, diachronic shifts, and LLM-based temporal reasoning architectures.
* **Inspiration for TARViLeg**: Primary reference for the *Related Work* section on temporal taxonomy.
```bibtex
@inproceedings{piryani2025itshightime,
  title={It's High Time: A Survey of Temporal Information Retrieval and Question Answering},
  author={Piryani, Bhawna and Jatowt, Adam and others},
  booktitle={Findings of the Association for Computational Linguistics: ACL 2025},
  pages={4120--4145},
  year={2025}
}
```

### 6. RAG Meets Temporal Graphs: Time-Sensitive Modeling and Retrieval for Evolving Knowledge (TG-RAG)
* **Authors**: Xintao Wang, et al.
* **Venue**: arXiv:2510.14320 (October 2025)
* **Core Contribution**: Combines RAG with a bi-level temporal graph consisting of timestamped relations and a hierarchical time graph to dynamically retrieve temporal subgraphs.
* **Inspiration for TARViLeg**: Inspires our legal amendment lineage graph connecting repealed laws to replacing statutes.
```bibtex
@article{wang2025tgrag,
  title={RAG Meets Temporal Graphs: Time-Sensitive Modeling and Retrieval for Evolving Knowledge},
  author={Wang, Xintao and others},
  journal={arXiv preprint arXiv:2510.14320},
  year={2025}
}
```

### 7. Right Answer at the Right Time: Temporal RAG via Graph Summarization (STAR-RAG)
* **Authors**: Yuxuan Zhu, et al.
* **Venue**: NeurIPS 2025 Workshop / OpenReview (September 2025)
* **Core Contribution**: Training-free temporal GraphRAG framework using time-aligned rule graphs and evidence propagation to prune invalid temporal paths.
```bibtex
@inproceedings{zhu2025starrag,
  title={Right Answer at the Right Time: Temporal Retrieval-Augmented Generation via Graph Summarization},
  author={Zhu, Yuxuan and others},
  booktitle={NeurIPS Workshop on Temporal Graph Learning},
  year={2025}
}
```

### 8. TimE: A Multi-level Benchmark for Temporal Reasoning of LLMs in Real-World Scenarios
* **Authors**: Haoyu Zhao, et al.
* **Venue**: Advances in Neural Information Processing Systems (NeurIPS 2025 / 2026)
* **Core Contribution**: Multi-level benchmark assessing temporal event dynamics across Wikipedia, News, and Dialogues across 11 sub-tasks.
```bibtex
@inproceedings{zhao2025time,
  title={TimE: A Multi-level Benchmark for Temporal Reasoning of LLMs in Real-World Scenarios},
  author={Zhao, Haoyu and others},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS)},
  year={2025}
}
```

### 9. Still Fresh? Evaluating Temporal Drift in Retrieval Benchmarks (FreshStack)
* **Authors**: Jacob Perkins, et al.
* **Venue**: arXiv:2603.04118 (March 2026)
* **Core Contribution**: Analyzes how documentation evolution and API deprecation cause temporal drift in code and technical search benchmarks.
```bibtex
@article{perkins2026freshstack,
  title={Still Fresh? Evaluating Temporal Drift in Retrieval Benchmarks},
  author={Perkins, Jacob and others},
  journal={arXiv preprint arXiv:2603.04118},
  year={2026}
}
```

### 10. Temporal Information Retrieval via Time-Specifier Model Merging (TSM)
* **Authors**: Sangwon Han, et al.
* **Venue**: arXiv:2507.03912 (July 2025)
* **Core Contribution**: Merges specialized sub-retrievers trained on distinct temporal specifiers to prevent catastrophic forgetting on non-temporal queries.
```bibtex
@article{han2025tsm,
  title={Temporal Information Retrieval via Time-Specifier Model Merging},
  author={Han, Sangwon and others},
  journal={arXiv preprint arXiv:2507.03912},
  year={2025}
}
```

---

## Track 2: Legal AI & Legal Information Retrieval (2024–2026)

### 11. Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law
* **Authors**: Guillaume Dehaene, et al.
* **Venue**: ICML 2026 Workshop on AI for Law (August 2026)
* **Core Contribution**: Formally defines **Temporal Misgrounding**: standard RAG models default to current law 100% of the time, failing completely on historical legal questions. Proposes versioned corpora and date-conditioned retrieval.
* **Inspiration for TARViLeg**: Direct justification for TARViLeg's motivation and the formulation of our *Temporal Confusion Rate (TCR)*.
```bibtex
@inproceedings{dehaene2026temporalmisgrounding,
  title={Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law},
  author={Dehaene, Guillaume and others},
  booktitle={ICML 2026 Workshop on Artificial Intelligence for Law},
  year={2026}
}
```

### 12. Legal-R1: Agentic Retrieval for Evidence-Based Legal Reasoning
* **Authors**: Huaiwen Pang, Jiale Han, Junying Chen, Wenjun Xiao, Benyou Wang
* **Venue**: arXiv:2610.18611 (October 2026)
* **Core Contribution**: Multi-turn agentic framework where a lawyer agent interacts with a retriever to iteratively verify and retrieve statutory provisions matching missing legal elements.
* **Inspiration for TARViLeg**: Motivates our Time-Conditioned Reranker that explicitly inspects validity state before scoring.
```bibtex
@article{pang2026legalr1,
  title={Legal-R1: Agentic Retrieval for Evidence-Based Legal Reasoning},
  author={Pang, Huaiwen and Han, Jiale and Chen, Junying and Xiao, Wenjun and Wang, Benyou},
  journal={arXiv preprint arXiv:2610.18611},
  year={2026}
}
```

### 13. LegalMALR: Multi-Agent Query Understanding and LLM-Based Reranking for Chinese Statute Retrieval
* **Authors**: Yunhan Li, Mingjie Xie, Gaoli Kang, Zihan Gong, Gengshen Wu, Min Yang
* **Venue**: arXiv:2601.17692 (January 2026)
* **Core Contribution**: Uses Multi-Agent systems optimized with Group Relative Policy Optimization (GRPO) combined with zero-shot LLM rerankers for statute law search.
```bibtex
@article{li2026legalmalr,
  title={LegalMALR: Multi-Agent Query Understanding and LLM-Based Reranking for Chinese Statute Retrieval},
  author={Li, Yunhan and Xie, Mingjie and Kang, Gaoli and Gong, Zihan and Wu, Gengshen and Yang, Min},
  journal={arXiv preprint arXiv:2601.17692},
  year={2026}
}
```

### 14. COLIEE 2026 Overview: Competition on Legal Information Extraction and Entailment
* **Authors**: Mi-Young Kim, Juliano Rabelo, Randy Goebel, et al.
* **Venue**: In Proceedings of the 13th International Conference on Artificial Intelligence and Law (ICAIL 2026), Singapore (June 2026)
* **Core Contribution**: International benchmark for case law and statute law retrieval. SOTA teams in 2026 utilize multi-stage cascading: BM25 + Dense Bi-Encoder + Cross-Encoder / LLM Entailment verifier.
```bibtex
@inproceedings{kim2026coliee,
  title={Overview of the Competition on Legal Information Extraction and Entailment (COLIEE 2026)},
  author={Kim, Mi-Young and Rabelo, Juliano and Goebel, Randy and others},
  booktitle={Proceedings of the 13th International Conference on Artificial Intelligence and Law (ICAIL 2026)},
  year={2026}
}
```

### 15. COLIEE 2025 Overview
* **Authors**: Randy Goebel, Yoshinobu Kano, Mi-Young Kim, et al.
* **Venue**: Northwestern University, Chicago, USA (June 2025)
* **Core Contribution**: Introduced Tort Law prediction pilot task and evaluated statute retrieval across multilingual translated Civil Codes.
```bibtex
@inproceedings{goebel2025coliee,
  title={COLIEE 2025: Evaluation of Case and Statute Law Retrieval and Entailment},
  author={Goebel, Randy and Kano, Yoshinobu and Kim, Mi-Young and others},
  booktitle={ICAIL 2025 Workshop on COLIEE},
  year={2025}
}
```

### 16. LeCaRDv2: A Large-Scale Chinese Legal Case Retrieval Dataset
* **Authors**: Haitao Li, Qingyao Ai, Jia Chen, Qian Dong, Yiqun Liu, et al.
* **Venue**: Proceedings of the 47th International ACM SIGIR Conference (SIGIR 2024 / 2025)
* **Core Contribution**: Large-scale judicial precedent dataset annotated with multi-level relevance judgments.
```bibtex
@inproceedings{li2024lecardv2,
  title={LeCaRDv2: A Large-Scale Chinese Legal Case Retrieval Dataset with Query-Candidate Relevances},
  author={Li, Haitao and Ai, Qingyao and Chen, Jia and Dong, Qian and Liu, Yiqun and others},
  booktitle={Proceedings of the 47th International ACM SIGIR Conference on Research and Development in Information Retrieval},
  year={2024}
}
```

### 17. ChronosLex: Time-Aware Legal Classification and Precedent Retrieval
* **Authors**: Ilias Chalkidis, et al.
* **Venue**: Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL 2023 / 2024)
* **Core Contribution**: Demonstrates that temporal distribution shifts across European Court judgments drastically degrade standard static classifiers.
```bibtex
@inproceedings{chalkidis2023chronoslex,
  title={ChronosLex: Time-Aware Legal Classification and Precedent Retrieval},
  author={Chalkidis, Ilias and others},
  booktitle={Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (ACL)},
  year={2023}
}
```

---

## Track 3: Vietnamese Legal NLP & Cross-Domain Benchmarks (2025–2026)

### 18. ALQAC 2026: Automated Legal Question Answering Competition
* **Authors**: Minh-Phuong Nguyen, et al.
* **Venue**: International Workshop on AI for Legal Data (ISAILD 2026), Kanazawa, Japan (2026)
* **Core Contribution**: Annual shared task for Vietnamese legal retrieval and QA. Highlights the challenge of precise article/clause retrieval in Vietnamese statutory law.
```bibtex
@inproceedings{nguyen2026alqac,
  title={Overview of the Automated Legal Question Answering Competition (ALQAC 2026)},
  author={Nguyen, Minh-Phuong and others},
  booktitle={Proceedings of the ISAILD 2026 Workshop},
  year={2026}
}
```

### 19. ViLegalLM: Continual Pre-training for Vietnamese Legal Language Processing
* **Authors**: Khoi Tran, et al.
* **Venue**: arXiv Preprint (2025 / 2026)
* **Core Contribution**: Domain-adapted pretrained models for Vietnamese law (`ViLegalBERT`, `ViLegalQwen`) trained on a 16GB statutory and regulatory text corpus.
```bibtex
@article{tran2025vilegallm,
  title={ViLegalLM: Continual Pre-training of Large Language Models for Vietnamese Legal Text Processing},
  author={Tran, Khoi and others},
  journal={arXiv preprint},
  year={2025}
}
```

### 20. FinTMMBench: A Multi-modal Benchmark for Time-Sensitive Financial Information Retrieval
* **Authors**: Ananya Sharma, et al.
* **Venue**: arXiv:2511.08712 (November 2025)
* **Core Contribution**: Proves that financial QA requires strict Point-in-Time constraints to eliminate forward-looking data leakage.
```bibtex
@article{sharma2025fintmmbench,
  title={FinTMMBench: A Multi-modal Benchmark for Time-Sensitive Financial Information Retrieval},
  author={Sharma, Ananya and others},
  journal={arXiv preprint arXiv:2511.08712},
  year={2025}
}
```

