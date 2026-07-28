"""Ingestion CLI.

Usage:
    cd /app/backend
    python -m app.ingest_cli                # ingest everything (idempotent)
    python -m app.ingest_cli --reset        # wipe collection and rebuild
    python -m app.ingest_cli --only faqs attractions
"""
import argparse

from app.rag.ingestion import ingest_all


def main():
    parser = argparse.ArgumentParser(description="AI Tourism RAG ingestion")
    parser.add_argument("--reset", action="store_true", help="delete + rebuild the collection")
    parser.add_argument("--only", nargs="*", default=None, help="limit to specific datasets")
    args = parser.parse_args()
    result = ingest_all(reset=args.reset, only=args.only)
    print("\nIngestion result:")
    for k, v in result["ingested"].items():
        print(f"  {k:<20} {v}")
    print(f"  {'TOTAL IN CHROMA':<20} {result['total_in_collection']}")
    print(f"  took {result['took_seconds']}s")


if __name__ == "__main__":
    main()
