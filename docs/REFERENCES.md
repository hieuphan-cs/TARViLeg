# Comprehensive Academic References for Time-Aware Legal Information Retrieval (TARViLeg)

*Compiled for the TARViLeg Research Project (Up to November 2026)*

This document provides the complete bibliography of relevant papers in **Temporal Information Retrieval (TIR)**, **Time-Aware RAG**, **Legal Information Retrieval (Legal IR)**, and **Vietnamese Legal NLP**. Each entry includes bibliographic metadata, BibTeX citations, core mechanisms, and its direct relevance/inspiration for TARViLeg.

---

## Track 1: Temporal Information Retrieval & Time-Aware RAG (2025–2026)

### 1. TEMPS: Temporal Sentence Embeddings for Temporal Information Retrieval
* **Authors**: Mourad Hassani, Julien Romero, Amel Bouzeghoub, Christian Jacquelinet
* **Venue**: EMNLP 2026 (`2026.emnlp-main.2657`) / arXiv:2609.28048 (2026)
* **Core Contribution**: Introduces *Temporal Textual Similarity (TTS)* and trains an anchor-date-conditioned temporal branch (`TEMPS`) attached to frozen semantic encoders via moment-matching into directional Gaussian distributions scored with Gaussian-KL inclusion.
* **Relevance to TARViLeg**: Motivates our continuous `GaussDecay` baseline, adapted in TARViLeg to training-free scalar validity intervals $[effect\_date, expire\_date]$.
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
* **Core Contribution**: Studies *overlapping-evolving environments* (laws and institutional regulations amended at clause granularity) via two-stage semantic retrieval + temporal reranking with exponential decay on normalized temporal distances and benchmark `TimelyQABench`.
* **Relevance to TARViLeg**: Precedent for clause-level evolving regulatory retrieval and inspiration for our `HalfLifeDecay` exponential temporal scoring baseline.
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

### 7. TIME: A Multi-level Benchmark for Temporal Reasoning of LLMs in Real-World Scenarios
* **Authors**: Shaohang Wei, Wei Li, Feifan Song, Wen Luo, Tianyi Zhuang, Haochen Tan, Zhijiang Guo, Houfeng Wang
* **Venue**: Advances in Neural Information Processing Systems (NeurIPS 2025 Spotlight) / arXiv:2505.12891 (2025)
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

---

## Track 2: Legal AI & Legal Information Retrieval (2024–2026)

### 8. Temporal Misgrounding in Legal RAG: A Versioned-Corpus Benchmark for French Tax Law
* **Authors**: Rose Cymbler, Daniel Guez, Laurent Fabre
* **Venue**: ICML 2026 Workshop on AI for Law / arXiv:2608.09393 (2026)
* **Core Contribution**: Formally defines **Temporal Misgrounding** on FiscalQA Pro, evaluating retrieval across 32,436 article-versions of the French General Tax Code (*Code Général des Impôts*, 1938–2031) using temporally conditioned multi-version indices.
* **Relevance to TARViLeg**: Defines temporal misgrounding and motivates safety metrics (`TVR@10`, `TCR`, `wTVR@10`) alongside nationwide multi-statute Vietnamese hierarchy modeling.
```bibtex
@inproceedings{cymbler2026temporalmisgrounding,
  title={Temporal Misgrounding in Legal {RAG}: A Versioned-Corpus Benchmark for {French} Tax Law},
  author={Cymbler, Rose and Guez, Daniel and Fabre, Laurent},
  booktitle={ICML 2026 Workshop on Artificial Intelligence for Law},
  note={arXiv:2608.09393},
  year={2026}
}
```

### 9. Legal-R1: Agentic Retrieval for Evidence-Based Legal Reasoning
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

### 10. LegalMALR: Multi-Agent Query Understanding and LLM-Based Reranking for Chinese Statute Retrieval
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

### 11. COLIEE 2025 Overview: Legal Case Law and Statute Law Information Retrieval and Entailment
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

### 12. LeCaRDv2: A Large-Scale Chinese Legal Case Retrieval Dataset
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

### 13. ChronosLex: Time-aware Incremental Training for Temporal Generalization of Legal Classification Tasks
* **Authors**: Santosh T.Y.S.S., Tuan-Quang Vuong, Matthias Grabmair
* **Venue**: Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024), pp. 3022–3039 (`2024.acl-long.166`)
* **Core Contribution**: Analyzes temporal distribution shifts and time-aware incremental training for temporal generalization in legal classification tasks.
```bibtex
@inproceedings{santosh2024chronoslex,
  title={{ChronosLex}: Time-aware Incremental Training for Temporal Generalization of Legal Classification Tasks},
  author={Santosh, T.Y.S.S. and Vuong, Tuan-Quang and Grabmair, Matthias},
  booktitle={Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)},
  pages={3022--3039},
  note={2024.acl-long.166},
  year={2024}
}
```

---

## Track 3: Vietnamese Legal NLP & Cross-Domain Benchmarks (2025–2026)

### 14. A Summary of the ALQAC 2025 Competition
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

### 15. ViLegalLM: Language Models for Vietnamese Legal Text
* **Authors**: Truong-Phuc Nguyen, Quy-Nhan Nguyen, Minh-Tien Nguyen
* **Venue**: Findings of the Association for Computational Linguistics: ACL 2026, pp. 36136–36150 (`2026.findings-acl.1801`)
* **Core Contribution**: Suite of domain-adapted Vietnamese legal pretrained language models (`ViLegalBERT`, `ViLegalQwen`) trained on a 16GB Vietnamese statutory corpus (`ViLegalTexts`) alongside synthetic legal NLI/QA benchmarks (`ViLegalNLI`, `ViLegalTF`, `ViLegalMCQ`).
```bibtex
@inproceedings{nguyen2026vilegallm,
  title={{ViLegalLM}: Language Models for {Vietnamese} Legal Text},
  author={Nguyen, Truong-Phuc and Nguyen, Quy-Nhan and Nguyen, Minh-Tien},
  booktitle={Findings of the Association for Computational Linguistics: ACL 2026},
  pages={36136--36150},
  note={2026.findings-acl.1801},
  year={2026}
}
```

---

## Track 4: Foundational Temporal IR & Harm-Aware IR Evaluation Metrics

### 16. IR Evaluation and Learning in the Presence of Forbidden Documents
* **Authors**: David Carmel, Nachshon Cohen, Amir Ingber, Elad Kravi
* **Venue**: Proceedings of the 45th International ACM SIGIR Conference (SIGIR 2022), pp. 556–566
* **Core Contribution**: Formalizes ranking evaluation when collections contain harmful/forbidden items via signed negative relevance gains and bounds-corrected $\text{nDCG}_{\min}$ / $\text{nDCG}_f$ normalization, preventing collapse from zero-gain clipping.
* **Relevance to TARViLeg**: Theoretical foundation for `nDCG_min@10`, explicitly penalizing temporally inapplicable (superseded or premature) legal provisions surfaced alongside relevant results.
```bibtex
@inproceedings{carmel2022forbidden,
  title={{IR} Evaluation and Learning in the Presence of Forbidden Documents},
  author={Carmel, David and Cohen, Nachshon and Ingber, Amir and Kravi, Elad},
  booktitle={Proceedings of the 45th International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR '22)},
  pages={556--566},
  year={2022}
}
```

### 17. Offline Evaluation without Gain
* **Authors**: Charles L. A. Clarke, Alexandra Vtyurina, Mark D. Smucker
* **Venue**: Proceedings of the 2020 ACM SIGIR International Conference on Theory of Information Retrieval (ICTIR 2020), pp. 185–192
* **Core Contribution**: Analyzes failures of binary/thresholded gain assumptions and introduces gain-free rank compatibility axioms.
```bibtex
@inproceedings{clarke2020offline,
  title={Offline Evaluation without Gain},
  author={Clarke, Charles L. A. and Vtyurina, Alexandra and Smucker, Mark D.},
  booktitle={Proceedings of the 2020 ACM SIGIR on International Conference on Theory of Information Retrieval (ICTIR '20)},
  pages={185--192},
  year={2020}
}
```

### 18. Offline Evaluation by Maximum Similarity to an Ideal Ranking
* **Authors**: Charles L. A. Clarke, Mark D. Smucker, Alexandra Vtyurina
* **Venue**: Proceedings of the 29th ACM International Conference on Information & Knowledge Management (CIKM 2020), pp. 225–234
* **Core Contribution**: Formulates rank-order compatibility separating helpful retrieval from harmful misinformation exposure (used in TREC Health Misinformation).
* **Relevance to TARViLeg**: Motivates `FirstCleanHit@10` and continuous harm-discounted `HD_NDCG@10` over binary all-or-nothing pass/fail cutoffs.
```bibtex
@inproceedings{clarke2020compatibility,
  title={Offline Evaluation by Maximum Similarity to an Ideal Ranking},
  author={Clarke, Charles L. A. and Smucker, Mark D. and Vtyurina, Alexandra},
  booktitle={Proceedings of the 29th ACM International Conference on Information \& Knowledge Management (CIKM '20)},
  pages={225--234},
  year={2020}
}
```

### 19. Survey of Temporal Information Retrieval and Related Applications
* **Authors**: Ricardo Campos, Gaël Dias, Alípio M. Jorge, Adam Jatowt
* **Venue**: ACM Computing Surveys (CSUR), Vol. 47, No. 2, Article 31 (2014), DOI: `10.1145/2619088`
* **Core Contribution**: Canonical taxonomy of Temporal IR, decoupling `(query_text, query_timestamp)` metadata from explicit vs. implicit temporal intents inside queries.
* **Relevance to TARViLeg**: Supports separating session `published_at` metadata from natural-language citizen queries in our test-time temporal resolver.
```bibtex
@article{campos2014survey,
  title={Survey of Temporal Information Retrieval and Related Applications},
  author={Campos, Ricardo and Dias, Ga{\"e}l and Jorge, Al{\'\i}pio M. and Jatowt, Adam},
  journal={ACM Computing Surveys (CSUR)},
  volume={47},
  number={2},
  pages={31:1--31:41},
  note={DOI: 10.1145/2619088},
  year={2014}
}
```

### 20. Temporal Information Retrieval
* **Authors**: Nattiya Kanhabua, Roi Blanco, Kjetil Nørvåg
* **Venue**: Foundations and Trends in Information Retrieval, Vol. 9, No. 3–4, pp. 91–208 (2015), DOI: `10.1561/1500000043`
* **Core Contribution**: Foundational monograph covering temporal query analysis, time-aware ranking models, and sensitivity to temporal resolver errors.
```bibtex
@article{kanhabua2015temporal,
  title={Temporal Information Retrieval},
  author={Kanhabua, Nattiya and Blanco, Roi and N{\o}rv{\aa}g, Kjetil},
  journal={Foundations and Trends in Information Retrieval},
  volume={9},
  number={3--4},
  pages={91--208},
  note={DOI: 10.1561/1500000043},
  year={2015}
}
```


