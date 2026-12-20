# Problem

## Who has the problem?

People who need to understand information spread across Japanese and English government and industry PDF documents—especially policy researchers, analysts, and students—often have to search, read, and compare long documents manually.

Existing options have limitations:

- **Manual PDF search:** Works for finding exact words, but struggles with paraphrased questions and information spread across multiple pages.
- **Ordinary keyword search:** May miss relevant passages when the question uses different wording or language from the document.
- **General-purpose AI chatbots:** Can produce fluent answers, but may not reliably ground every claim in the supplied documents or identify the exact source page.
- **Translation tools:** Help with language barriers, but do not automatically combine evidence across documents or explain where an answer came from.

## Problem statement

Researchers and analysts working with Japanese and English policy PDFs need a reliable way to ask questions across documents and receive concise answers supported by traceable page-level evidence, because manual search and general-purpose AI tools make cross-document research slow and difficult to verify.

# Users and example questions

## User types

1. **Policy and industry analysts**
   - Need to find policy details, figures, and statements quickly.
   - Need evidence they can verify before using information in reports.

2. **University students and academic researchers**
   - Need to understand long reports and compare findings across documents.
   - May work with both Japanese and English source material.

3. **Business and strategy researchers**
   - Need to understand government priorities, industry trends, and policy comparisons.
   - Need to distinguish what the documents actually say from information that requires external research.

## Japanese example questions

1. **Factual lookup:** この資料では、対象となる政策の主な目的は何ですか？
2. **Number from a table:** 表に記載されている対象分野ごとの予算額はいくらですか？
3. **Cross-page summary:** この報告書の複数の章を踏まえて、政策の背景、目的、主な施策をまとめてください。
4. **Comparison:** 2つの資料では、産業政策の優先事項にどのような共通点と違いがありますか？
5. **Cannot be answered from the documents:** 私の会社は現在、この制度の補助金を申請できますか？

## English example questions

1. **Factual lookup:** What is the main objective of the policy described in this document?
2. **Number from a table:** What budget amount is listed for each target sector in the table?
3. **Cross-page summary:** Summarize the background, objectives, and major measures discussed across the report.
4. **Comparison:** What are the main similarities and differences between the industrial policy priorities in these two documents?
5. **Cannot be answered from the documents:** Is my company currently eligible to apply for this subsidy?

*Note: These are representative evaluation questions. Before using them as benchmark questions, verify that the selected documents contain the evidence needed to answer the answerable questions. The final two questions intentionally require information outside the document collection.*

# Success metrics

These are initial hypotheses. They should be revised after establishing a baseline with the actual document collection and evaluation questions.

| Metric | Definition | Starting target |
|---|---|---:|
| Retrieval Recall@5 | Percentage of questions for which at least one relevant evidence passage appears in the top 5 retrieved passages | ≥ 80% |
| Citation accuracy | Percentage of cited answers whose cited document and page actually support the associated claim | ≥ 90% |
| Answer correctness | Percentage of answerable questions receiving an answer consistent with the source documents | ≥ 80% |
| Abstention accuracy | Percentage of unanswerable questions correctly identified as not answerable from the available documents | ≥ 90% |
| Language coverage | Retrieval and answer quality measured separately on Japanese and English evaluation questions | ≥ 75% in each language |
| Page ingestion coverage | Percentage of expected PDF pages successfully represented in the processed dataset | ≥ 98% |
| Demo response time | Time from submitting a question to receiving a response, measured on the demo environment | ≤ 10 seconds |

Targets are provisional, not achieved results. Evaluate them on a manually checked set of questions with known supporting passages, expected answers, and page references.

# Non-goals

Shiori-RAG will initially focus on document-grounded research over a small, controlled collection of Japanese and English PDFs.

It will **not** initially:

- **Search the entire internet:** The first version uses a defined document collection so that answers can be evaluated against known sources.
- **Replace professional policy, legal, or financial advice:** The system helps users explore documents; it does not make decisions for them.
- **Guarantee that every PDF can be parsed perfectly:** Complex layouts, scanned pages, charts, and tables may require specialized extraction or manual review.
- **Provide real-time policy or subsidy eligibility information:** The initial collection may be outdated and does not contain users' individual circumstances.
- **Support every file format:** Initial development focuses on PDF documents.
- **Build a production multi-user platform:** Authentication, access control, enterprise deployment, and large-scale operations are outside the initial demo scope.
- **Train a foundation language model:** The project focuses on document processing, retrieval, evaluation, and evidence-grounded answers using existing models.

# Risks

| Risk | Why it matters | Mitigation |
|---|---|---|
| PDF parsing quality | Tables, charts, multi-column layouts, and scanned pages may produce incomplete or incorrectly ordered text. | Preserve page-level provenance, track extraction quality flags, and manually inspect difficult pages. |
| Licence and usage terms | Government and third-party PDFs may have different reuse, redistribution, and attribution conditions. | Check the licence and terms for each document before distributing documents or extracted content. |
| Japanese retrieval quality | Japanese text does not use spaces between words, and ordinary tokenization may produce poor retrieval results. | Evaluate Japanese tokenization and chunking separately; compare keyword and semantic retrieval. |
| Cross-language retrieval | Japanese questions may need to retrieve English passages, and vice versa. | Include Japanese-to-English and English-to-Japanese questions in the evaluation set. |
| Table and numerical accuracy | A parser may extract a number but lose its row or column heading, making the number misleading. | Test table questions separately and preserve table context wherever possible. |
| Unsupported answers | A model may answer questions using general knowledge even when the documents do not contain the answer. | Include unanswerable questions and require evidence-based abstention. |
| Demo cost and latency | Hosted embedding or language-model APIs may introduce usage costs and slow responses. | Start with a small document collection, record token usage and latency, and compare local and hosted options. |
| Evaluation quality | A small or poorly labelled question set may make performance appear better than it really is. | Manually verify questions, supporting passages, expected answers, and page references; report the size and limitations of the evaluation set. |

