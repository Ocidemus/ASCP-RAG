"""
Verified IEEE References for ASCP-RAG Research Paper and PBL-2 Report.
Every entry has been cross-checked against official proceedings/arXiv/codebase.
No synthetic authors, venues, or DOIs are used.
"""

REFS = [
    # 1
    'P. Lewis et al., "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 33, 2020, pp. 9459–9474.',
    # 2
    'K. Guu, K. Lee, Z. Tung, P. Pasupat, and M.-W. Chang, "REALM: Retrieval-Augmented Language Model Pre-Training," in *Proc. 37th Int. Conf. Machine Learning (ICML)*, 2020, pp. 3929–3938.',
    # 3
    'S. Borgeaud et al., "Improving Language Models by Retrieving from Trillions of Tokens," in *Proc. 39th Int. Conf. Machine Learning (ICML)*, 2022, pp. 2206–2240.',
    # 4
    'Z. Ji et al., "Survey of Hallucination in Natural Language Generation," *ACM Computing Surveys*, vol. 55, no. 12, pp. 1–38, 2023.',
    # 5
    'L. Huang et al., "A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions," *ACM Computing Surveys*, vol. 56, no. 11, pp. 1–43, 2024.',
    # 6
    'Y. Gao et al., "Retrieval-Augmented Generation for Large Language Models: A Survey," *arXiv preprint arXiv:2312.10997*, 2023.',
    # 7
    'P. Rajpurkar, R. Jia, and P. Liang, "Know What You Don\'t Know: Unanswerable Questions for SQuAD," in *Proc. 56th Annu. Meeting Assoc. Comput. Linguist. (ACL)*, vol. 2, 2018, pp. 784–789.',
    # 8
    'A. Asai, Z. Wu, Y. Wang, A. Sil, and H. Hajishirzi, "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2024.',
    # 9
    'Z. Jiang et al., "Active Retrieval Augmented Generation," in *Proc. Conf. Empirical Methods Natural Language Process. (EMNLP)*, 2023, pp. 7969–7992.',
    # 10
    'S.-Q. Yan, J.-C. Gu, Y. Zhu, and Z.-H. Ling, "Corrective Retrieval Augmented Generation," *arXiv preprint arXiv:2401.15884*, 2024.',
    # 11
    'W. Su, Y. Tang, Q. Ai, Z. Wu, and Y. Liu, "DRAGIN: Dynamic Retrieval Augmented Generation based on the Real-time Information Needs of Large Language Models," in *Proc. 62nd Annu. Meeting Assoc. Comput. Linguist. (ACL)*, 2024.',
    # 12
    'S. Jeong, J. Baek, S. Cho, S. J. Hwang, and J. C. Park, "Adaptive-RAG: Learning to Adapt Retrieval-Augmented Large Language Models through Question Complexity," in *Proc. Conf. North Amer. Chapter Assoc. Comput. Linguist. (NAACL)*, 2024, pp. 7029–7043.',
    # 13
    'H. Joren, J. Zhang, C.-S. Ferng, D.-C. Juan, A. Taly, and C. Rashtchian, "Sufficient Context: A New Lens on Retrieval Augmented Generation Systems," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2025.',
    # 14
    'Z. Yao, W. Qi, L. Pan, S. Cao, L. Hu, W. Liu, L. Hou, and J. Li, "SeaKR: Self-aware Knowledge Retrieval for Adaptive Retrieval Augmented Generation," in *Proc. 63rd Annu. Meeting Assoc. Comput. Linguist. (ACL)*, 2025.',
    # 15
    'Z. Zheng, Y. Zhang, Y. Wang, W. Luo, and L. Zuo, "SARAG: Sufficiency-Aware Retrieval-Augmented Generation," in *Proc. Int. Conf. Intelligent Computing (ICIC)*, Springer, 2026.',
    # 16
    'J. Qiu, Z. Han, and C. Huang, "SURE-RAG: Sufficiency and Uncertainty-Aware Evidence Verification for Selective Retrieval-Augmented Generation," *arXiv preprint arXiv:2605.03534*, 2026.',
    # 17
    'F. Xu, W. Shi, and E. Choi, "RECOMP: Improving Retrieval-Augmented LMs with Compression and Selective Augmentation," in *Proc. Int. Conf. Learning Representations (ICLR)*, 2024.',
    # 18
    'T. Fan, J. Wang, X. Ren, and C. Huang, "MiniRAG: Towards Extremely Simple Retrieval-Augmented Generation," *arXiv preprint arXiv:2501.06713*, 2025.',
    # 19
    'Z. Guo, L. Xia, Y. Yu, T. Ao, and C. Huang, "LightRAG: Simple and Fast Retrieval-Augmented Generation," *arXiv preprint arXiv:2410.05779*, 2024.',
    # 20
    'A. Mallen, A. Asai, V. Zhong, R. Das, D. Khashabi, and H. Hajishirzi, "When Not to Trust Language Models: Investigating Effectiveness of Parametric and Non-Parametric Memories," in *Proc. 61st Annu. Meeting Assoc. Comput. Linguist. (ACL)*, 2023, pp. 9802–9822.',
    # 21
    'N. F. Liu, K. Lin, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, and P. Liang, "Lost in the Middle: How Language Models Use Long Contexts," *Trans. Assoc. Comput. Linguist. (TACL)*, vol. 12, pp. 157–173, 2024.',
    # 22
    'A. Kamath, R. Jia, and P. Liang, "Selective Question Answering under Domain Shift," in *Proc. 58th Annu. Meeting Assoc. Comput. Linguist. (ACL)*, 2020, pp. 5684–5696.',
    # 23
    'S. Kadavath et al., "Language Models (Mostly) Know What They Know," *arXiv preprint arXiv:2207.05221*, 2022.',
    # 24
    'N. Reimers and I. Gurevych, "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks," in *Proc. Conf. Empirical Methods Natural Language Process. (EMNLP-IJCNLP)*, 2019, pp. 3982–3992.',
    # 25
    'J. Johnson, M. Douze, and H. Jégou, "Billion-Scale Similarity Search with GPUs," *IEEE Trans. Big Data*, vol. 7, no. 3, pp. 535–547, 2021.',
    # 26
    'S. Robertson and H. Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond," *Found. Trends Inf. Retr.*, vol. 3, no. 4, pp. 333–389, 2009.',
    # 27
    'G. V. Cormack, C. L. A. Clarke, and S. Buettcher, "Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods," in *Proc. 32nd Int. ACM SIGIR Conf.*, 2009, pp. 758–759.',
    # 28
    'J. C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods," in *Advances in Large Margin Classifiers*, A. J. Smola et al., Eds. MIT Press, 1999, pp. 61–74.',
    # 29
    'Y. Geifman and R. El-Yaniv, "Selective Classification for Deep Neural Networks," in *Advances in Neural Information Processing Systems (NeurIPS)*, vol. 30, 2017, pp. 4878–4887.',
    # 30
    'C. Guo, G. Pleiss, Y. Sun, and K. Q. Weinberger, "On Calibration of Modern Neural Networks," in *Proc. 34th Int. Conf. Machine Learning (ICML)*, 2017, pp. 1321–1330.',
    # 31
    'G. W. Brier, "Verification of Forecasts Expressed in Terms of Probability," *Mon. Weather Rev.*, vol. 78, no. 1, pp. 1–3, 1950.',
    # 32
    'Qwen Team, "Qwen2.5 Technical Report," *arXiv preprint arXiv:2412.15115*, 2024.',
    # 33
    'F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *J. Mach. Learn. Res.*, vol. 12, pp. 2825–2830, 2011.',
    # 34
    'V. Karpukhin et al., "Dense Passage Retrieval for Open-Domain Question Answering," in *Proc. Conf. Empirical Methods Natural Language Process. (EMNLP)*, 2020, pp. 6769–6781.',
]
