# Data Card: Shiori-RAG Corpus

**Last reviewed:** 2026-12-08  
**Corpus status:** Research prototype  
**Corpus scope:** METI trade white-paper documents, Japanese and English

## 1. Purpose

This data card describes the source documents used by Shiori-RAG.

The corpus is used to develop and evaluate a bilingual Japanese-English question-answering system for policy and industry documents.

The system is intended to:

- Retrieve relevant information from the selected documents.
- Answer questions in Japanese or English.
- Provide document and PDF page references for supporting evidence.
- Abstain when the available documents do not contain sufficient evidence.

The initial corpus contains 8 PDF files and 213 PDF pages from Japan's Ministry of Economy, Trade and Industry (METI).

The corpus is deliberately small and controlled so that extraction quality, retrieval results, and citations can be inspected and evaluated.

Only documents included in this corpus count as evidence for the initial system.

## 2. Sources

All documents are from METI's White Paper on International Economy and Trade, covering 2025 and 2026.

| Document | Language | Publication date | Source URL |
|---|---|---|---|
| 2025 Executive Summary | English | 2025 | [PDF](https://www.meti.go.jp/files/900011799.pdf) |
| 2025 Executive Summary | Japanese | 2025 | [PDF](https://www.meti.go.jp/report/tsuhaku2025/pdf/2025_gaiyo.pdf) |
| 2025 Overview Slides | English | 2025 | [PDF](https://www.meti.go.jp/files/900011800.pdf) |
| 2025 Overview Slides | Japanese | 2025 | [PDF](https://www.meti.go.jp/report/tsuhaku2025/pdf/2025_ppt.pdf) |
| 2025 Part II, Chapter 3, Section 5: Global South Co-creation | English | 2025 | [PDF](https://www.meti.go.jp/english/report/data/wp2025/pdf/2-3-5.pdf) |
| 2025 Part II, Chapter 3, Section 5: Global South Co-creation | Japanese | 2025 | [PDF](https://www.meti.go.jp/report/tsuhaku2025/pdf/2-3-5.pdf) |
| 2026 Trade White Paper Summary | English | 2026 | [PDF](https://www.meti.go.jp/english/report/data/2026WTO/pdf/0630_001a.pdf) |
| 2026 Trade White Paper Summary | Japanese | 2026 | [PDF](https://www.meti.go.jp/report/tsuhaku2026/pdf/2026_gaiyo.pdf) |

**Language-pair notes**

The Japanese and English files are not all equivalent translations.

- `full`: Corresponding sections are available in both languages.
- `near`: The documents cover approximately the same material but have some differences.
- `partial`: One language version contains less material than the other.

The 2026 English summary contains 42 pages, while the Japanese summary contains 57 pages. Therefore, questions about content appearing only in the additional Japanese pages cannot be expected to have equivalent English evidence.

The pair classifications are recorded in `data/manifest.csv`.

**Source verification**

The manifest records the source URL verification status for each file. In particular, the 2025 English section PDF and 2026 Japanese summary still need direct URL verification. Do not interpret their presence in the manifest as proof that every source URL has been independently checked.

## 3. Licence and obligations

### 3.1 METI terms and PDL 1.0

METI's website Terms of Use state that, unless otherwise specified, website content may be used under the Public Data License (Version 1.0).

Official references:

- [METI Terms of Use](https://www.meti.go.jp/english/other/terms_of_use.html)
- [METI Terms of Use Appendix](https://www.meti.go.jp/english/other/terms_of_use2.html)
- [Public Data License (Version 1.0) — Digital Agency](https://www.digital.go.jp/en/resources/open_data/public_data_license_v1.0)

The following are the practical obligations Shiori-RAG will follow when using eligible METI content.

### 3.2 Required attribution

When using METI content, provide the source name and a link to the relevant original source.

The project will identify:

- The report title.
- METI as the source organization.
- The original PDF or source page URL.
- The date accessed, where appropriate.
- PDL 1.0 and a link to its official terms.

### 3.3 Disclose processing and modifications

Shiori-RAG extracts, normalizes, chunks, and indexes PDF content.

When processed content is displayed or reused, the project must state that it has been processed and identify the entity responsible for processing it.

Processed content must not be presented in a way that makes it appear that the Government of Japan or METI created the processed version in its original form.

Suggested attribution:

> Source: White Paper on International Economy and Trade 2025, Ministry of Economy, Trade and Industry of Japan (METI), [original PDF URL] (accessed 2026-10-23). PDL 1.0: https://www.digital.go.jp/en/resources/open_data/public_data_license_v1.0  
> Text extracted and processed by the Shiori-RAG project.

The actual source URL and access date must be filled in for each document.

### 3.4 Third-party rights

METI's terms do not automatically clear rights belonging to third parties.

If a document contains photographs, charts, illustrations, datasets, or other material owned by another party, the project must check the relevant rights and conditions before reusing that material, unless the rights are explicitly cleared.

Content obtained from external databases or APIs must also follow the relevant provider's terms.

### 3.5 Other restrictions

The project must also:

- Respect any specific laws or restrictions applicable to particular content.
- Avoid using METI logos, symbols, and other excluded organizational marks as though they were freely reusable content.
- Avoid presenting processed material as an official METI publication.
- Recheck the terms if METI updates its conditions.

PDL 1.0 is compatible with CC BY 4.0 for eligible content, but this does not remove third-party rights or other applicable restrictions.

This section is the project's operational interpretation of the published terms, not a legal opinion.

## 4. Exclusions

### 4.1 Direct JETRO publications

JETRO publications are not included as direct source documents in the initial corpus.

Reason:

JETRO's published website terms restrict reproduction, publication, distribution, modification, and other use of its content without prior written permission.

Since Shiori-RAG is intended to extract, process, index, and potentially display document excerpts, the project will not include JETRO publications unless the relevant permission or licence is confirmed.

Official reference:

https://www.jetro.go.jp/en/legal/

This is a conservative project decision, not a claim that every possible use of JETRO material is prohibited.

### 4.2 Third-party charts and data inside METI PDFs

Some METI overview slides and reports contain charts that credit external organizations and data providers.

Examples recorded in the manifest include:

- IMF
- UN Comtrade
- OECD
- CEIC
- Global Trade Atlas
- JETRO
- IEA
- OPEC
- Other external statistical and research providers

These credits indicate that some material may have rights or conditions separate from METI's own content.

**Handling policy:**

1. Preserve the original PDF and its source metadata for traceability.
2. Record third-party credits in the `third_party_notes` field of `data/manifest.csv`.
3. Do not reproduce chart images or third-party visual material in the public demo until the relevant rights have been reviewed.
4. Do not display extracted chart-label text as public excerpts until its source and reuse conditions have been checked.
5. Where possible, prefer text-only executive summaries with lower third-party material risk.
6. If a chart or dataset is needed for a public-facing feature, verify its individual provider terms or obtain permission first.

Simple numerical data and certain simple tables or graphs may be treated differently under copyright law and PDL 1.0. However, the project will not assume that every chart, dataset, visualization, or compilation is automatically cleared.

## 5. How the data was collected

The documents were selected manually from METI's Japanese and English trade white-paper pages.

The initial source selection and download records cover:

**2026-10-22 to 2026-10-23**

The project uses:

`scripts/download_meti.py`

to download the selected PDFs into:

`data/raw/`

The script also records:

- Original source URL.
- Access date.
- PDF page count.
- File size.
- SHA-256 checksum.
- Licence description.
- Third-party material notes.

The resulting metadata is stored in:

`data/manifest.csv`

The raw PDF files are excluded from the Git repository. The manifest is retained so that the corpus can be traced and, where permitted, reproduced.

A matching SHA-256 checksum can be used to verify that a downloaded PDF has not changed.

## 6. Known issues

**Status: To be completed and validated on Day 3.**

The following areas need to be inspected during the parsing and extraction evaluation:

- Japanese PDF text extraction quality.
- English PDF text extraction quality.
- Table and chart extraction accuracy.
- Reading order in multi-column layouts.
- Footnotes and references attached to nearby text.
- Difference between printed page numbers and actual PDF page indices.
- Text extraction from slides with very little body text.
- Cross-language document alignment.
- Third-party chart and data attribution.

On Day 3, record actual observations rather than assumptions.

For every significant issue, include:

1. The affected document filename.
2. The affected PDF page number.
3. What went wrong.
4. Which parser or processing stage caused the issue, if known.
5. Whether the issue affects retrieval, answer correctness, or citation accuracy.
6. What mitigation is planned.

Do not report parser performance as validated until the parser benchmark has valid anchor matches.

## 7. Reproduction

From the repository root:

```powershell
uv sync
uv run python scripts/download_meti.py
```

The script downloads the initial corpus into `data/raw/` and updates `data/manifest.csv`.

Use the manifest to verify source URLs, access dates, page counts, and SHA-256 checksums.

For details about the corpus-selection decision, see:

`docs/decisions/ADR-001-corpus-selection.md`