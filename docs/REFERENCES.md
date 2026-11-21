# Comprehensive Academic References for Time-Aware Legal Information Retrieval (TARViLeg)

*Compiled for the TARViLeg Research Project (Up to November 2026)*

This document provides the complete bibliography of relevant papers in **Temporal Information Retrieval (TIR)**, **Time-Aware RAG**, **Legal Information Retrieval (Legal IR)**, and **Vietnamese Legal NLP**. Each entry includes bibliographic metadata, BibTeX citations, core mechanisms, and its direct relevance/inspiration for TARViLeg.

---

## Track 1: Temporal Information Retrieval & Time-Aware RAG (2025–2026)

### 1. TEMPS: Temporal Sentence Embeddings for Temporal Information Retrieval
* **Authors**: Mourad Hassani, Julien Romero, Amel Bouzeghoub, Christian Jacquelinet
* **Venue**: EMNLP 2026 (`2026.emnlp-main.2657`) / arXiv:2609.28048 (2026)
* **Core Contribution**: Introduces *Temporal Textual Similarity (TTS)* and a modular temporal branch (`TEMPS`) attached to frozen dense semantic retrievers. Models validity intervals via continuous Gaussian distributions and optimizes an alignment loss without manual supervision.
* **Inspiration for TARViLeg**: Provides the theoretical foundation for transforming discrete statutory validity intervals $[effect\_date, expire\_date]$ into continuous, differentiable temporal kernels.
```bibtex
@inproceedings{hassani2026temps,
  title={{TEMPS}: Temporal Sentence Embeddings for Temporal Information Retrieval},
  author={Hassani, Mourad and Romero, Julien and Bouzeghoub, Amel and Jacquelinet, Christian},
  booktitle={Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
  note={2026.emnlp-main.2657, arXiv:2609.28048},
  year={2026}
}
```

### 2. TimelyRAG: Semantic-Temporal Hybrid Retrieval for Time-Critical Question Answering in Overlapping-Evolving Documents
* **Authors**: Youngeun Nam, Joeun Kim, Hwanjun Song, Susik Yoon, Jae-Gil Lee, Byung Suk Lee
* **Venue**: Findings of EMNLP 2026, pp. 8414–8430 / arXiv:2609.11572 (2026)
* **Core Contribution**: Proposes a semantic-temporal hybrid retrieval framework demonstrating that evolving document corpora benefit from explicit temporal decay functions preventing obsolete versions from surfacing.
* **Inspiration for TARViLeg**: Guides the design of our Soft Temporal Decay baseline scoring function $\exp(-\lambda \cdot \Delta t)$.
```bibtex
@inproceedings{nam2026timelyrag,
  title={{TimelyRAG}: Semantic-Temporal Hybrid Retrieval for Time-Critical Question Answering in Overlapping-Evolving Documents},
  author={Nam, Youngeun and Kim, Joeun and Song, Hwanjun and Yoon, Susik and Lee, Jae-Gil and Lee, Byung Suk},
  booktitle={Findings of the Association for Computational Linguistics: EMNLP 2026},
  pages={8414--8430},
  note={arXiv:2609.11572},
  year={2026}
}
```

### 3. TMRL: Efficient Temporal-aware Matryoshka Adaptation for Temporal Information Retrieval
* **Authors**: Tuan-Luc Huynh, Weiqing Wang, Trung Le, Thuy-Trang Vu, Dragan Gašević, Yuan-Fang Li, Thanh-Toan Do
* **Venue**: EMNLP 2026 (`2026.emnlp-main.249`) / arXiv:2601.05549 (2026)
* **Core Contribution**: Integrates Matryoshka Representation Learning (MRL) with temporal priors, embedding a dedicated temporal subspace inside standard dense vectors to prevent catastrophic semantic degradation.
* **Inspiration for TARViLeg**: Inspires chunk representations where vector prefix dimensions encode semantic meaning while trailing dimensions encode legal validity intervals.
```bibtex
@inproceedings{huynh2026tmrl,
  title={Efficient Temporal-aware Matryoshka Adaptation for Temporal Information Retrieval},
  author={Huynh, Tuan-Luc and Wang, Weiqing and Le, Trung and Vu, Thuy-Trang and Ga\v{s}evi\'c, Dragan and Li, Yuan-Fang and Do, Thanh-Toan},
  booktitle={Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
  note={2026.emnlp-main.249, arXiv:2601.05549},
  year={2026}
}
```

### 4. TEMPO: A Realistic Multi-Domain Benchmark for Temporal Reasoning-Intensive Retrieval
* **Authors**: Abdelrahman Abdallah, Mohammed Ali, Muhammad Abdul-Mageed, Adam Jatowt
* **Venue**: EMNLP 2026 (`2026.emnlp-main.291`) / arXiv:2601.09523 (2026)
* **Core Contribution**: Establishes a multi-domain benchmark for temporal reasoning-intensive retrieval.
* **Inspiration for TARViLeg**: Motivates dedicated temporal evaluation metrics alongside standard relevance ranking metrics.
```bibtex
@inproceedings{abdallah2026tempo,
  title={{TEMPO}: A Realistic Multi-Domain Benchmark for Temporal Reasoning-Intensive Retrieval},
  author={Abdallah, Abdelrahman and Ali, Mohammed and Abdul-Mageed, Muhammad and Jatowt, Adam},
  booktitle={Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing (EMNLP)},
  note={2026.emnlp-main.291, arXiv:2601.09523},
  year={2026}
}
```

### 5. It’s High Time: A Survey of Temporal Question Answering
* **Authors**: Bhawna Piryani, Abdelrahman Abdallah, Jamshid Mozafari, Avishek Anand, Adam Jatowt
* **Venue**: ACL 2026 (Vol. 1: Long Papers), pp. 28852–28881 (`2026.acl-long.1332`) / arXiv:2505.20243 (2026)
* **Core Contribution**: Comprehensive survey categorizing corpus temporality, time-expression normalization, diachronic shifts, and temporal QA architectures.
* **Inspiration for TARViLeg**: Primary reference for the *Related Work* section on temporal taxonomy.
```bibtex
@inproceedings{piryani2025itshightime,
  title={It's High Time: A Survey of Temporal Question Answering},
  author={Piryani, Bhawna and Abdallah, Abdelrahman and Mozafari, Jamshid and Anand, Avishek and Jatowt, Adam},
  booktitle={Proceedings of the Annual Meeting of the Association for Computational Linguistics (ACL 2026, Volume 1: Long Papers)},
  pages={28852--28881},
  note={2026.acl-long.1332, arXiv:2505.20243},
  year={2026}
}
```

### 6. RAG Meets Temporal Graphs: Time-Sensitive Modeling and Retrieval for Evolving Knowledge (TG-RAG)
* **Authors**: Jiale Han, Austin Cheung, Yubai Wei, Zheng Yu, Xusheng Wang, Bing Zhu, Yi Yang
* **Venue**: arXiv:2510.13590 (2025)
* **Core Contribution**: Combines RAG with a bi-level temporal graph consisting of timestamped relations and a hierarchical time graph to dynamically retrieve temporal subgraphs.
* **Inspiration for TARViLeg**: Inspires our legal amendment lineage graph connecting repealed laws to replacing statutes.
```bibtex
@article{han2025tgrag,
  title={{RAG} Meets Temporal Graphs: Time-Sensitive Modeling and Retrieval for Evolving Knowledge},
  author={Han, Jiale and Cheung, Austin and Wei, Yubai and Yu, Zheng and Wang, Xusheng and Zhu, Bing and Yang, Yi},
  journal={arXiv preprint arXiv:2510.13590},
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

### 8. TIME: A Multi-level Benchmark for Temporal Reasoning of LLMs in Real-World Scenarios
* **Authors**: Shaohang Wei, Wei Li, Feifan Song, Wen Luo, Tianyi Zhuang, Haochen Tan, Zhijiang Guo, Houfeng Wang
* **Venue**: Advances in Neural Information Processing Systems (NeurIPS 2025) / arXiv:2505.12891 (2025)
* **Core Contribution**: Multi-level benchmark assessing temporal reasoning across real-world scenarios.
```bibtex
@inproceedings{wei2025time,
  title={{TIME}: A Multi-level Benchmark for Temporal Reasoning of {LLMs} in Real-World Scenarios},
  author={Wei, Shaohang and Li, Wei and Song, Feifan and Luo, Wen and Zhuang, Tianyi and Tan, Haochen and Guo, Zhijiang and Wang, Houfeng},
  booktitle={Advances in Neural Information Processing Systems (NeurIPS)},
  note={arXiv:2505.12891},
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
* **Authors**: Rose Cymbler, Laurent Fabre, Daniel Guez
* **Venue**: ICML 2026 Workshop on AI for Law / arXiv:2608.09393 (2026)
* **Core Contribution**: Formally defines **Temporal Misgrounding** on a versioned-corpus benchmark for French Tax Law and studies date-conditioned retrieval.
* **Inspiration for TARViLeg**: Direct justification for TARViLeg's motivation and document-gated baselines (`TVR@10`, `TCR`).
```bibtex
@inproceedings{cymbler2026temporalmisgrounding,
  title={Temporal Misgrounding in Legal {RAG}: A Versioned-Corpus Benchmark for {French} Tax Law},
  author={Cymbler, Rose and Fabre, Laurent and Guez, Daniel},
  booktitle={ICML 2026 Workshop on Artificial Intelligence for Law},
  note={arXiv:2608.09393},
  year={2026}
}
```

### 12. Legal-R1: Agentic Retrieval for Evidence-Based Legal Reasoning
* **Authors**: Huaiwen Pang, Jiale Han, Junying Chen, Wenjun Xiao, Benyou Wang
* **Venue**: arXiv:2610.18611 (October 2026)
* **Core Contribution**: Multi-turn agentic framework where a lawyer agent interacts with a retriever to iteratively verify and retrieve statutory provisions matching missing legal elements.
```bibtex
@article{pang2026legalr1,
  title={{Legal-R1}: Agentic Retrieval for Evidence-Based Legal Reasoning},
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
  title={{LegalMALR}: Multi-Agent Query Understanding and {LLM}-Based Reranking for {Chinese} Statute Retrieval},
  author={Li, Yunhan and Xie, Mingjie and Kang, Gaoli and Gong, Zihan and Wu, Gengshen and Yang, Min},
  journal={arXiv preprint arXiv:2601.17692},
  year={2026}
}
```

### 14. COLIEE 2025 Overview: Legal Case Law and Statute Law Information Retrieval and Entailment
* **Authors**: Randy Goebel, Yoshinobu Kano, Mi-Young Kim, Calum Kwan, Ken Satoh, Hiroaki Yamada, Masaharu Yoshioka
* **Venue**: Proceedings of ICAIL 2025 (2025)
* **Core Contribution**: International competition and benchmark evaluating legal case law and statute law retrieval and entailment.
```bibtex
@inproceedings{goebel2025coliee,
  title={An Overview of the {COLIEE} 2025 Competition: Legal Case Law and Statute Law Information Retrieval and Entailment},
  author={Goebel, Randy and Kano, Yoshinobu and Kim, Mi-Young and Kwan, Calum and Satoh, Ken and Yamada, Hiroaki and Yoshioka, Masaharu},
  booktitle={Proceedings of ICAIL 2025},
  year={2025}
}
```

### 15. LeCaRDv2: A Large-Scale Chinese Legal Case Retrieval Dataset
* **Authors**: Haitao Li, Yunqiu Shao, Yueyue Wu, Qingyao Ai, Yixiao Ma, Yiqun Liu
* **Venue**: Proceedings of the 47th International ACM SIGIR Conference (SIGIR 2024)
* **Core Contribution**: Large-scale Chinese judicial case retrieval dataset annotated with query-candidate relevance judgments.
```bibtex
@inproceedings{li2024lecardv2,
  title={{LeCaRDv2}: A Large-Scale {Chinese} Legal Case Retrieval Dataset with Query-Candidate Relevances},
  author={Li, Haitao and Shao, Yunqiu and Wu, Yueyue and Ai, Qingyao and Ma, Yixiao and Liu, Yiqun},
  booktitle={Proceedings of the 47th International ACM SIGIR Conference on Research and Development in Information Retrieval},
  year={2024}
}
```

### 16. ChronosLex: Time-aware Incremental Training for Temporal Generalization of Legal Classification Tasks
* **Authors**: Santosh T.Y.S.S., Tuan-Quang Vuong, Matthias Grabmair
* **Venue**: Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024), pp. 3060–3075 (`2024.acl-long.166`)
* **Core Contribution**: Analyzes temporal distribution shifts and time-aware incremental training for temporal generalization in legal classification tasks.
```bibtex
@inproceedings{santosh2024chronoslex,
  title={{ChronosLex}: Time-aware Incremental Training for Temporal Generalization of Legal Classification Tasks},
  author={Santosh, T.Y.S.S. and Vuong, Tuan-Quang and Grabmair, Matthias},
  booktitle={Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)},
  pages={3060--3075},
  note={2024.acl-long.166},
  year={2024}
}
```

---

## Track 3: Vietnamese Legal NLP & Cross-Domain Benchmarks (2025–2026)

### 17. A Summary of the ALQAC 2025 Competition
* **Authors**: Dinh-Truong Do, Son T. Luu, Trang Pham, Trung Vo, Tan-Minh Nguyen, Ha-Thanh Nguyen, Vu Tran, Le-Minh Nguyen
* **Venue**: Proceedings of KSE 2025 (2025)
* **Core Contribution**: Annual shared task for Vietnamese legal retrieval and QA highlighting the challenge of precise article/clause retrieval in Vietnamese statutory law.
```bibtex
@inproceedings{do2025alqac,
  title={A Summary of the {ALQAC} 2025 Competition},
  author={Do, Dinh-Truong and Luu, Son T. and Pham, Trang and Vo, Trung and Nguyen, Tan-Minh and Nguyen, Ha-Thanh and Tran, Vu and Nguyen, Le-Minh},
  booktitle={Proceedings of KSE 2025},
  year={2025}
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

