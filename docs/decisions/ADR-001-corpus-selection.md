# ADR-001: Use METI Public Documents as the Initial Corpus

- **Date:** 2026-10-20
- **Status:** Accepted

## Context

Shiori-RAG needs a document collection that can be used to develop and evaluate a question-answering system for Japanese and English policy and industry documents.

The corpus should meet three main requirements:

1. **Authority:** Documents should come from reliable sources, preferably organizations that publish or support official policy and industry information.
2. **Language coverage:** The collection should include Japanese and English documents so that we can evaluate retrieval across both languages.
3. **Verifiability:** Answers should be traceable to specific source documents and PDF pages.

The initial corpus should also be small enough to inspect manually and use in repeatable experiments.

## Options considered

### Option A: Wikipedia dump

Use a Wikipedia dump as the initial document collection.

**Advantages:**
- Large amount of content.
- Covers many topics.
- Available in multiple languages.
- Useful for general-purpose retrieval experiments.

**Disadvantages:**
- Content is community-maintained rather than official policy documentation.
- Japanese and English articles are not necessarily equivalent translations.
- Articles may change over time.
- Less directly relevant to the project's focus on Japanese policy and industry documents.

### Option B: arXiv papers

Use research papers published on arXiv.

**Advantages:**
- Many technical and research-oriented documents.
- Useful for testing long-document question answering.
- Many papers are available as PDFs.

**Disadvantages:**
- The collection is focused mainly on research publications rather than government policy and industry information.
- Japanese and English coverage may be uneven.
- Paper structures, terminology, and subject areas vary considerably.
- It is less representative of the documents Shiori-RAG initially aims to support.

### Option C: METI public documents

Use publicly available documents published by Japan's Ministry of Economy.

**Advantages:**
- Directly relevant to Japanese economic policy, industry, and international business.
- Provides authoritative source material.
- Japanese and English documents are available, allowing cross-lingual experiments.
- Answers can be checked against the original documents and their page numbers.

**Disadvantages:**
- PDFs may contain complex layouts, tables, charts, and scanned pages.
- English and Japanese documents may differ in structure, detail, or publication date.
- Reuse and redistribution conditions must be checked for each source.
- The initial collection is smaller than a general-purpose corpus.

## Decision

We will use publicly available METI and JETRO documents as the initial corpus for Shiori-RAG.

The initial collection will focus on Japanese and English policy and industry documents relevant to the project's intended use cases.

Where corresponding Japanese and English versions exist, we will use them for cross-lingual retrieval experiments. We will verify that the documents are genuinely corresponding versions before treating them as translation pairs.

Each document will be tracked with metadata such as its source organization, title, language, publication information, and source location.

The ingestion pipeline will preserve document-level and page-level provenance so that retrieved evidence can be traced back to its original PDF page.

## Consequences and trade-offs

**Benefits:**
- The corpus is closely aligned with the project's intended application.
- Official source documents make it easier to verify factual claims.
- Japanese and English material supports meaningful cross-lingual evaluation.
- A controlled collection makes manual inspection and repeatable experiments more practical.

**Costs and limitations:**
- PDF parsing will require special attention to tables, charts, scanned pages, and complex layouts.
- Public availability does not automatically mean unrestricted reuse or redistribution. Licence and usage terms must be checked.
- The smaller corpus may not represent every type of Japanese policy or industry document.
- Japanese and English documents may not contain identical information, which can affect evaluation.

## Revisit this decision if

We will reconsider this decision if:

1. Licence or usage conditions prevent the intended use of important documents.
2. Parsing quality is consistently too poor to recover reliable text and page-level evidence.
3. The collection does not provide enough Japanese and English material for meaningful evaluation.
4. The project expands beyond Japanese policy and industry documents into a broader domain.

If the decision changes, we will create a new ADR documenting the replacement decision rather than silently rewriting the history of this one.