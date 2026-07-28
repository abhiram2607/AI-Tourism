"""Repeatable, idempotent ingestion pipeline: CSV + PDF -> BGE-M3 -> ChromaDB.

Deterministic ids (city::category::record_id) make re-ingestion idempotent.
CSV rows are NEVER split (small structured records); PDFs use page-aware,
paragraph-boundary chunking with configurable overlap. Extracted map/image
files live on disk under ASSETS_DIR and are referenced by asset_path
metadata — Chroma never stores binaries.
"""
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd

from app import config
from app.rag.embeddings import Embedder
from app.rag.vectorstore import ChromaStore

logger = config.get_logger("ingestion")

CITY = config.DEFAULT_CITY
STATE_FILE = Path(config.CHROMA_PATH) / "ingest_state.json"

# in-memory ingestion status for the admin UI
INGEST_STATUS: Dict = {"state": "idle", "detail": "", "started_at": None, "finished_at": None, "stats": {}}


# ----------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------

def _clean(v) -> str:
    if v is None:
        return ""
    s = str(v).strip()
    return "" if s.lower() in ("nan", "none", "null") else s


def _bool(v) -> Optional[bool]:
    s = _clean(v).lower()
    if s in ("yes", "true", "1"):
        return True
    if s in ("no", "false", "0"):
        return False
    return None


def _meta(base: Dict, **extra) -> Dict:
    """Sanitize metadata for Chroma (scalars only, drop empties)."""
    md = {}
    for k, v in {**base, **extra}.items():
        if v is None:
            continue
        if isinstance(v, (bool, int, float)):
            md[k] = v
        else:
            s = _clean(v)
            if s:
                md[k] = s[:500]
    return md


def _row_lines(row: pd.Series, skip: Tuple[str, ...] = ()) -> str:
    """Dynamically map ALL actual non-empty columns into readable lines."""
    lines = []
    for col, val in row.items():
        if col in skip:
            continue
        s = _clean(val)
        if s:
            label = col.replace("_", " ").strip().title()
            lines.append(f"{label}: {s}")
    return "\n".join(lines)


def _read_csv(name: str) -> Optional[pd.DataFrame]:
    path = config.PROCESSED_DIR / CITY / f"{name}.csv"
    if not path.exists():
        logger.warning("Dataset missing: %s", path)
        return None
    df = pd.read_csv(path)
    df.columns = [c.strip() for c in df.columns]
    return df


# ----------------------------------------------------------------------
# CSV dataset builders — each returns list of (id, text, metadata)
# ----------------------------------------------------------------------

def build_attractions() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("attractions")
    if df is None:
        return []
    # enrich with AI metadata scores when available
    scores: Dict[str, Dict] = {}
    ai = _read_csv("ai_metadata")
    if ai is not None:
        for _, r in ai.iterrows():
            pid = _clean(r.get("place_id"))
            if pid:
                scores[pid] = r.to_dict()
    docs = []
    for _, row in df.iterrows():
        rid = _clean(row.get("attraction_id")) or _clean(row.get("place_name"))
        name = _clean(row.get("place_name"))
        text = f"ATTRACTION: {name} ({_clean(row.get('category'))}) in Varanasi\n" + _row_lines(row, skip=("attraction_id", "source"))
        sc = scores.get(rid)
        md_scores = {}
        if sc is not None:
            interesting = ["History Score", "Family Score", "Photography Score", "Religious Score", "Accessibility Score", "Budget Score", "Popularity Score", "Hidden Gem Score"]
            parts = [f"{k}: {_clean(sc.get(k))}" for k in interesting if _clean(sc.get(k))]
            if parts:
                text += "\nAI Interest Scores (0-10) — " + ", ".join(parts)
            for k in interesting:
                v = _clean(sc.get(k))
                if v:
                    try:
                        md_scores[k.lower().replace(" ", "_")] = float(v)
                    except ValueError:
                        pass
        md = _meta(
            {
                "city": CITY,
                "category": "attractions",
                "entity_type": "attraction",
                "entity_name": name,
                "record_id": rid,
                "source": "attractions.csv",
                "source_type": "csv",
                "family_friendly": _bool(row.get("family_friendly")),
                "wheelchair_accessible": _bool(row.get("wheelchair_accessible")),
                "budget_category": _clean(row.get("budget_category")),
                "sub_category": _clean(row.get("category")),
            },
            **md_scores,
        )
        docs.append((f"{CITY}::attractions::{rid}", text, md))
    return docs


def build_hotels() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("hotels")
    if df is None:
        return []
    docs = []
    for _, row in df.iterrows():
        rid = _clean(row.get("hotel_id"))
        name = _clean(row.get("Hotel Name"))
        text = f"HOTEL: {name} in Varanasi\n" + _row_lines(row, skip=("hotel_id",))
        md = _meta(
            {
                "city": CITY,
                "category": "hotels",
                "entity_type": "hotel",
                "entity_name": name,
                "record_id": rid,
                "source": "hotels.csv",
                "source_type": "csv",
                "budget_category": _clean(row.get("Budget Category")),
            }
        )
        docs.append((f"{CITY}::hotels::{rid}", text, md))
    return docs


def build_restaurants() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("restaurants")
    if df is None:
        return []
    docs = []
    for _, row in df.iterrows():
        rid = _clean(row.get("restaurant_id"))
        name = _clean(row.get("restaurant_name"))
        text = f"RESTAURANT: {name} in Varanasi\n" + _row_lines(row, skip=("restaurant_id",))
        md = _meta(
            {
                "city": CITY,
                "category": "restaurants",
                "entity_type": "restaurant",
                "entity_name": name,
                "record_id": rid,
                "source": "restaurants.csv",
                "source_type": "csv",
                "family_friendly": _bool(row.get("family_friendly")),
                "wheelchair_accessible": _bool(row.get("wheelchair_accessible")),
                "budget_category": _clean(row.get("price_range")),
            }
        )
        docs.append((f"{CITY}::restaurants::{rid}", text, md))
    return docs


def build_faqs() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("faqs")
    if df is None:
        return []
    docs = []
    for i, row in df.iterrows():
        q = _clean(row.get("Question"))
        a = _clean(row.get("Answer"))
        if not q or not a:
            continue
        text = f"TOURIST FAQ ({_clean(row.get('Category'))})\nQ: {q}\nA: {a}"
        md = _meta(
            {
                "city": CITY,
                "category": "faqs",
                "entity_type": "faq",
                "entity_name": q[:120],
                "record_id": f"FAQ{i:04d}",
                "source": _clean(row.get("Source")) or "faqs.csv",
                "source_type": "csv",
                "sub_category": _clean(row.get("Category")),
            }
        )
        docs.append((f"{CITY}::faqs::FAQ{i:04d}", text, md))
    return docs


def build_travel_tips() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("travel_tips")
    if df is None:
        return []
    docs = []
    for i, row in df.iterrows():
        rid = _clean(row.get("Tip_ID")) or f"TIP{i:04d}"
        tip = _clean(row.get("Tip"))
        if not tip:
            continue
        text = f"TRAVEL TIP ({_clean(row.get('Category'))}): {tip}"
        md = _meta(
            {
                "city": CITY,
                "category": "travel_tips",
                "entity_type": "tip",
                "entity_name": tip[:120],
                "record_id": rid,
                "source": "travel_tips.csv",
                "source_type": "csv",
                "sub_category": _clean(row.get("Category")),
            }
        )
        docs.append((f"{CITY}::travel_tips::{rid}", text, md))
    return docs


def build_festivals() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("festivals")
    if df is None:
        return []
    docs = []
    for i, row in df.iterrows():
        name = _clean(row.get("Festival"))
        text = f"FESTIVAL: {name} in Varanasi\n" + _row_lines(row)
        md = _meta(
            {
                "city": CITY,
                "category": "festivals",
                "entity_type": "festival",
                "entity_name": name,
                "record_id": f"FEST{i:03d}",
                "source": "festivals.csv",
                "source_type": "csv",
            }
        )
        docs.append((f"{CITY}::festivals::FEST{i:03d}", text, md))
    return docs


def build_restrictions() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("restrictions")
    if df is None:
        return []
    docs = []
    for i, row in df.iterrows():
        rid = _clean(row.get("restriction_id")) or f"RST{i:03d}"
        place = _clean(row.get("Place"))
        text = f"VISITOR RESTRICTIONS at {place}, Varanasi\n" + _row_lines(row, skip=("restriction_id", "place_id"))
        md = _meta(
            {
                "city": CITY,
                "category": "restrictions",
                "entity_type": "restriction",
                "entity_name": place,
                "record_id": rid,
                "source": "restrictions.csv",
                "source_type": "csv",
            }
        )
        docs.append((f"{CITY}::restrictions::{rid}", text, md))
    return docs


def build_emergency() -> List[Tuple[str, str, Dict]]:
    df = _read_csv("emergency_services")
    if df is None:
        return []
    docs = []
    for i, row in df.iterrows():
        rid = _clean(row.get("emergency_id")) or f"EMG{i:03d}"
        place = _clean(row.get("place_name"))
        text = f"EMERGENCY SERVICES near {place}, Varanasi (verified dataset record)\n" + _row_lines(row, skip=("emergency_id", "place_id"))
        md = _meta(
            {
                "city": CITY,
                "category": "emergency_services",
                "entity_type": "emergency",
                "entity_name": place,
                "record_id": rid,
                "source": "emergency_services.csv",
                "source_type": "csv",
            }
        )
        docs.append((f"{CITY}::emergency_services::{rid}", text, md))
    return docs


def build_distances() -> List[Tuple[str, str, Dict]]:
    """Group the distance matrix by source place — one semantic doc per place."""
    df = _read_csv("distance_matrix")
    if df is None:
        return []
    docs = []
    for src, grp in df.groupby("source_place_name"):
        src_name = _clean(src)
        rid = _clean(grp.iloc[0].get("source_place_id")) or src_name
        lines = [f"DISTANCES & NEARBY PLACES from {src_name}, Varanasi:"]
        for _, row in grp.sort_values("nearby_rank").iterrows():
            nb = _clean(row.get("nearby_place_name"))
            walk_d = _clean(row.get("walking_distance"))
            walk_t = _clean(row.get("walking_time"))
            drive_d = _clean(row.get("driving_distance"))
            drive_t = _clean(row.get("driving_time"))
            lines.append(f"- {nb}: walk {walk_d} ({walk_t}), drive {drive_d} ({drive_t})")
        md = _meta(
            {
                "city": CITY,
                "category": "distance_matrix",
                "entity_type": "distances",
                "entity_name": src_name,
                "record_id": rid,
                "source": "distance_matrix.csv",
                "source_type": "csv",
            }
        )
        docs.append((f"{CITY}::distance_matrix::{rid}", "\n".join(lines), md))
    return docs


# ----------------------------------------------------------------------
# PDF ingestion — page-aware chunking + map/image asset references
# ----------------------------------------------------------------------

PDF_TITLES = {
    "1_tourism_statistics.pdf": ("Varanasi Tourism Statistics Report", "stats"),
    "2_city_overview_maps.pdf": ("Varanasi City Overview & Maps", "overview"),
    "3_site_accessibility_maps.pdf": ("Varanasi Site Accessibility Maps", "access"),
}


def _page_assets(prefix: str, page_num: int) -> List[str]:
    """Match pre-extracted image files (stored on disk, not in Chroma)."""
    maps_dir = config.ASSETS_DIR / "images" / "city_maps"
    if not maps_dir.exists():
        return []
    pattern = f"{prefix}-p{page_num}-"
    return sorted(f"city_maps/{p.name}" for p in maps_dir.iterdir() if p.name.startswith(pattern))


def _chunk_text(text: str) -> List[str]:
    """Paragraph-boundary chunking with overlap (prose only)."""
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) <= config.CHUNK_SIZE:
        return [text] if text else []
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        if len(cur) + len(p) + 2 <= config.CHUNK_SIZE:
            cur = f"{cur}\n\n{p}".strip()
        else:
            if cur:
                chunks.append(cur)
            # keep overlap tail for continuity
            tail = cur[-config.CHUNK_OVERLAP:] if cur else ""
            cur = f"{tail}\n\n{p}".strip() if tail else p
            while len(cur) > config.CHUNK_SIZE:  # very long paragraph — hard split
                chunks.append(cur[: config.CHUNK_SIZE])
                cur = cur[config.CHUNK_SIZE - config.CHUNK_OVERLAP :]
    if cur:
        chunks.append(cur)
    return chunks


def build_pdfs() -> List[Tuple[str, str, Dict]]:
    import fitz  # PyMuPDF

    docs = []
    if not config.PDF_DIR.exists():
        return docs
    for pdf_file in sorted(config.PDF_DIR.glob("*.pdf")):
        title, prefix = PDF_TITLES.get(pdf_file.name, (pdf_file.stem.replace("_", " ").title(), pdf_file.stem[:8]))
        try:
            pdf = fitz.open(pdf_file)
        except Exception as exc:  # noqa: BLE001
            logger.error("Cannot open PDF %s: %s", pdf_file, exc)
            continue
        for page_idx in range(len(pdf)):
            page_num = page_idx + 1
            page_text = pdf[page_idx].get_text("text").strip()
            assets = _page_assets(prefix, page_num)
            base_md = {
                "city": CITY,
                "category": "documents",
                "entity_type": "pdf",
                "document_name": title,
                "source": pdf_file.name,
                "source_type": "pdf",
                "page_number": page_num,
            }
            # text chunks
            for ci, chunk in enumerate(_chunk_text(page_text)):
                h = hashlib.md5(f"{pdf_file.name}:{page_num}:{ci}".encode()).hexdigest()[:12]
                md = _meta(base_md, content_type="text", entity_name=f"{title} — page {page_num}", record_id=h)
                if assets:
                    md["asset_path"] = assets[0]
                docs.append((f"{CITY}::pdf::{h}", f"[{title}, page {page_num}]\n{chunk}", md))
            # map/image asset reference docs (binary stays on disk!)
            for ai_, asset in enumerate(assets):
                h = hashlib.md5(f"{asset}".encode()).hexdigest()[:12]
                caption = page_text[:400] if page_text else title
                kind = "accessibility map" if prefix == "access" else "city map"
                text = (
                    f"MAP / VISUAL ASSET: {kind} of Varanasi from '{title}', page {page_num}.\n"
                    f"Related page content: {caption}"
                )
                md = _meta(
                    base_md,
                    content_type="map",
                    entity_name=f"{kind.title()} — {title} p{page_num}",
                    record_id=h,
                    asset_path=asset,
                )
                docs.append((f"{CITY}::pdf_asset::{h}", text, md))
        pdf.close()
    return docs


# ----------------------------------------------------------------------
# orchestrator
# ----------------------------------------------------------------------

BUILDERS = {
    "attractions": build_attractions,
    "hotels": build_hotels,
    "restaurants": build_restaurants,
    "faqs": build_faqs,
    "travel_tips": build_travel_tips,
    "festivals": build_festivals,
    "restrictions": build_restrictions,
    "emergency_services": build_emergency,
    "distance_matrix": build_distances,
    "pdf_documents": build_pdfs,
}


def ingest_all(reset: bool = False, only: Optional[List[str]] = None) -> Dict:
    """Run the full (idempotent) ingestion pipeline. Returns stats."""
    global INGEST_STATUS
    INGEST_STATUS = {"state": "running", "detail": "starting", "started_at": datetime.now(timezone.utc).isoformat(), "finished_at": None, "stats": {}}
    t0 = time.time()
    try:
        if reset:
            ChromaStore.reset()
        stats = {}
        for name, builder in BUILDERS.items():
            if only and name not in only:
                continue
            INGEST_STATUS["detail"] = f"building {name}"
            docs = builder()
            if not docs:
                stats[name] = 0
                continue
            ids = [d[0] for d in docs]
            texts = [d[1] for d in docs]
            metas = [d[2] for d in docs]
            INGEST_STATUS["detail"] = f"embedding {name} ({len(docs)} docs)"
            logger.info("Embedding %s: %s documents", name, len(docs))
            embeddings = Embedder.encode_documents(texts)
            ChromaStore.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metas)
            stats[name] = len(docs)
        total = ChromaStore.count()
        result = {
            "ingested": stats,
            "total_in_collection": total,
            "took_seconds": round(time.time() - t0, 1),
            "finished_at": datetime.now(timezone.utc).isoformat(),
        }
        INGEST_STATUS.update({"state": "completed", "detail": "done", "finished_at": result["finished_at"], "stats": result})
        try:
            STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            STATE_FILE.write_text(json.dumps(result, indent=2))
        except Exception:  # noqa: BLE001
            pass
        logger.info("Ingestion complete: %s", result)
        return result
    except Exception as exc:  # noqa: BLE001
        INGEST_STATUS.update({"state": "failed", "detail": str(exc)[:300], "finished_at": datetime.now(timezone.utc).isoformat()})
        logger.exception("Ingestion failed")
        raise


def last_ingest_info() -> Dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:  # noqa: BLE001
            return {}
    return {}
