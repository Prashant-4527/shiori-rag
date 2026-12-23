"""Turn the raw PDFs listed in the manifest into one JSON line per page."""

import csv
import json
import re
from pathlib import Path

from shiori_rag.config import DATA_DIR, PROCESSED_DIR, RAW_DIR
from shiori_rag.extract import extract_pages
from shiori_rag.normalize import clean_display, digit_share, search_form

# Layout classification based on the section suffix in each PDF filename.
LAYOUT = {
    "exec-summary": "prose",
    "p2-c3-s5_global-south-co-creation": "report",
    "overview-slides": "slides",
    "summary": "slides",
}

NEAR_EMPTY = 80  # Fewer characters than this: likely a divider or cover page.
CHART_HEAVY = 0.25  # More digits than this: likely a page of chart labels.

REQUIRED_MANIFEST_COLUMNS = {
    "filename",
    "doc",
    "corpus",
    "lang",
    "pair_id",
    "pair_quality",
}


# These document-level fields are copied into every page record so that
# provenance and bilingual-pair information remain available downstream.
PROVENANCE_FIELDS = (
    "pair_id",
    "pair_quality",
    "source_url",
    "url_verified",
    "accessed",
    "sha256",
    "licence",
    "third_party_notes",
)


def _required_value(row, field, *, filename):
    """Return a required manifest value or raise an actionable error."""
    value = row.get(field)
    if value is None or not value.strip():
        raise ValueError(
            f"Manifest entry for '{filename}' is missing required value '{field}'."
        )
    return value.strip()


def parse_document_metadata(row):
    """Validate one manifest row and return normalized document metadata.

    The manifest schema uses `filename`, `doc`, and `lang` (not `doc_id` and
    `language`). The canonical doc_id is therefore derived from the PDF stem.
    """
    filename = _required_value(row, "filename", filename="<unknown>")
    doc_id = Path(filename).stem

    match = re.fullmatch(r"(.+)_(en|ja)_(.+)", doc_id)
    if not match:
        raise ValueError(
            f"Invalid document ID derived from filename '{filename}': '{doc_id}'. "
            "Expected '<document>_<en|ja>_<section>'."
        )

    inferred_doc, inferred_lang, section = match.groups()

    manifest_doc = _required_value(row, "doc", filename=filename)
    if inferred_doc != manifest_doc:
        raise ValueError(
            f"Document mismatch for '{filename}': filename identifies "
            f"'{inferred_doc}', but manifest 'doc' is '{manifest_doc}'."
        )

    if section not in LAYOUT:
        raise ValueError(
            f"Unknown layout section '{section}' for document '{doc_id}'. "
            f"Known sections: {', '.join(sorted(LAYOUT))}."
        )

    lang = _required_value(row, "lang", filename=filename)
    if lang not in {"en", "ja"}:
        raise ValueError(
            f"Unsupported language '{lang}' for document '{doc_id}'; expected 'en' or 'ja'."
        )
    if lang != inferred_lang:
        raise ValueError(
            f"Language mismatch for '{doc_id}': manifest says '{lang}', "
            f"but filename says '{inferred_lang}'."
        )

    corpus = _required_value(row, "corpus", filename=filename)

    return {
        "doc_id": doc_id,
        "corpus": corpus,
        "lang": lang,
        "layout": LAYOUT[section],
    }


def read_manifest():
    """Read the CSV manifest and validate its header before ingestion."""
    manifest_path = DATA_DIR / "manifest.csv"
    with manifest_path.open(encoding="utf-8-sig", newline="") as fh:
        reader = csv.DictReader(fh)
        fieldnames = set(reader.fieldnames or [])
        missing = REQUIRED_MANIFEST_COLUMNS - fieldnames
        if missing:
            raise ValueError(
                f"Manifest '{manifest_path}' is missing required columns: "
                f"{', '.join(sorted(missing))}."
            )
        return list(reader)


def ingest():
    """Extract, normalize, and serialize every page listed in the manifest."""
    rows = read_manifest()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    records = []
    for row in rows:
        metadata = parse_document_metadata(row)
        filename = row["filename"].strip()
        layout = metadata["layout"]
        pdf_path = RAW_DIR / filename

        if not pdf_path.is_file():
            raise FileNotFoundError(
                f"PDF listed in manifest was not found: {pdf_path}"
            )

        pages = extract_pages(pdf_path, drop_edges=(layout == "report"))

        # Preserve document-level provenance and bilingual alignment metadata.
        provenance = {
            field: (row.get(field) or "").strip()
            for field in PROVENANCE_FIELDS
        }

        for page in pages:
            display = clean_display(page.text)
            flags = []
            if len(display) < NEAR_EMPTY:
                flags.append("near_empty")
            if digit_share(display) > CHART_HEAVY:
                flags.append("chart_heavy")

            records.append(
                {
                    "doc_id": metadata["doc_id"],
                    "corpus": metadata["corpus"],
                    "lang": metadata["lang"],
                    "file": filename,
                    "pair_id": provenance["pair_id"],
                    "pair_quality": provenance["pair_quality"],
                    "source_url": provenance["source_url"],
                    "url_verified": provenance["url_verified"],
                    "accessed": provenance["accessed"],
                    "sha256": provenance["sha256"],
                    "licence": provenance["licence"],
                    "third_party_notes": provenance["third_party_notes"],
                    "pdf_page": page.pdf_page,
                    "layout": layout,
                    "text": display,
                    "text_search": search_form(display),
                    "n_chars": len(display),
                    "flags": flags,
                    "dropped_markers": page.dropped_markers,
                    "dropped_edge_lines": page.dropped_edge_lines,
                }
            )

    out = PROCESSED_DIR / "pages.jsonl"
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")

    return records, out


def main():
    records, out = ingest()
    print(f"{len(records)} pages written to {out}\n")
    print(
        f"{'document':<60}{'pages':>6}{'chars':>8}{'empty':>6}"
        f"{'chart':>6}{'marks':>6}{'edges':>6}"
    )

    for doc_id in dict.fromkeys(record["doc_id"] for record in records):
        document_records = [r for r in records if r["doc_id"] == doc_id]
        print(
            f"{doc_id[:58]:<60}"
            f"{len(document_records):>6}"
            f"{sum(r['n_chars'] for r in document_records):>8}"
            f"{sum('near_empty' in r['flags'] for r in document_records):>6}"
            f"{sum('chart_heavy' in r['flags'] for r in document_records):>6}"
            f"{sum(r['dropped_markers'] for r in document_records):>6}"
            f"{sum(r['dropped_edge_lines'] for r in document_records):>6}"
        )


if __name__ == "__main__":
    main()
