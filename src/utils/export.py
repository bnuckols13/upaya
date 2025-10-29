"""
BDAS Data Export Utilities

Export narratives and significations to various formats.
"""
import csv
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from database.models import Narrative
from database.operations import get_all_narratives, export_to_dict


def export_to_csv(output_path: Path = None) -> Path:
    """
    Export all narratives and significations to CSV.

    Args:
        output_path: Optional path for CSV file. If None, uses data/exports/

    Returns:
        Path: Location of exported CSV file
    """
    if output_path is None:
        export_dir = Path(__file__).parent.parent.parent / "data" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = export_dir / f"bdas_export_{timestamp}.csv"

    # Get all narratives
    narratives = get_all_narratives(order_by_date=True)

    # Define CSV columns
    columns = [
        "id",
        "date",
        "primary_paramita",
        "word_count",
        "narrative_text",
        "authentic",
        "performative",
        "bypassing",
        "transformative",
        "neutral",
        "reactive",
        "context",
        "secondary_paramitas",
        "created_at",
    ]

    # Write CSV
    with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=columns)
        writer.writeheader()

        for narrative in narratives:
            row = {
                "id": narrative.id,
                "date": narrative.date.isoformat(),
                "primary_paramita": narrative.primary_paramita,
                "word_count": narrative.word_count,
                "narrative_text": narrative.narrative_text,
                "created_at": narrative.created_at.isoformat(),
            }

            # Add signification data if present
            if narrative.signification:
                sig = narrative.signification
                row.update({
                    "authentic": sig.authentic,
                    "performative": sig.performative,
                    "bypassing": sig.bypassing,
                    "transformative": sig.transformative,
                    "neutral": sig.neutral,
                    "reactive": sig.reactive,
                    "context": sig.context,
                    "secondary_paramitas": sig.secondary_paramitas or "",
                })
            else:
                # Fill with empty values if no signification
                row.update({
                    "authentic": "",
                    "performative": "",
                    "bypassing": "",
                    "transformative": "",
                    "neutral": "",
                    "reactive": "",
                    "context": "",
                    "secondary_paramitas": "",
                })

            writer.writerow(row)

    return output_path


def export_to_json(output_path: Path = None) -> Path:
    """
    Export all narratives and significations to JSON.

    Args:
        output_path: Optional path for JSON file. If None, uses data/exports/

    Returns:
        Path: Location of exported JSON file
    """
    if output_path is None:
        export_dir = Path(__file__).parent.parent.parent / "data" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = export_dir / f"bdas_export_{timestamp}.json"

    # Get all narratives
    narratives = get_all_narratives(order_by_date=True)

    # Convert to dict
    data = {
        "export_date": datetime.now().isoformat(),
        "total_narratives": len(narratives),
        "narratives": [export_to_dict(n) for n in narratives]
    }

    # Write JSON
    with open(output_path, 'w', encoding='utf-8') as jsonfile:
        json.dump(data, jsonfile, indent=2, ensure_ascii=False)

    return output_path


def export_narratives_to_markdown(output_path: Path = None) -> Path:
    """
    Export all narratives to a single Markdown file.

    Args:
        output_path: Optional path for Markdown file. If None, uses data/exports/

    Returns:
        Path: Location of exported Markdown file
    """
    if output_path is None:
        export_dir = Path(__file__).parent.parent.parent / "data" / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = export_dir / f"bdas_narratives_{timestamp}.md"

    # Get all narratives (oldest first for chronological reading)
    narratives = get_all_narratives(order_by_date=False)
    narratives_sorted = sorted(narratives, key=lambda n: n.date)

    with open(output_path, 'w', encoding='utf-8') as mdfile:
        # Header
        mdfile.write("# BDAS Narrative Collection\n\n")
        mdfile.write(f"**Export Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        mdfile.write(f"**Total Narratives**: {len(narratives)}\n\n")
        mdfile.write("---\n\n")

        # Write each narrative
        for narrative in narratives_sorted:
            mdfile.write(f"## {narrative.date.isoformat()} - {narrative.primary_paramita}\n\n")
            mdfile.write(f"**Word count**: {narrative.word_count}\n\n")

            # Narrative text
            mdfile.write(f"{narrative.narrative_text}\n\n")

            # Signification
            if narrative.signification:
                sig = narrative.signification
                mdfile.write("### Self-Signification\n\n")
                mdfile.write("**Practice Authenticity**:\n")
                mdfile.write(f"- Authentic: {sig.authentic:.1f}%\n")
                mdfile.write(f"- Performative: {sig.performative:.1f}%\n")
                mdfile.write(f"- Bypassing: {sig.bypassing:.1f}%\n\n")

                mdfile.write("**Impact Quality**:\n")
                mdfile.write(f"- Transformative: {sig.transformative:.1f}%\n")
                mdfile.write(f"- Neutral: {sig.neutral:.1f}%\n")
                mdfile.write(f"- Reactive: {sig.reactive:.1f}%\n\n")

                mdfile.write(f"**Context**: {sig.context}\n\n")

                if sig.secondary_paramitas:
                    mdfile.write(f"**Secondary Paramitas**: {sig.secondary_paramitas}\n\n")

            mdfile.write("---\n\n")

    return output_path


def export_all_formats() -> Dict[str, Path]:
    """
    Export data in all available formats.

    Returns:
        Dict mapping format name to file path
    """
    exports = {
        "csv": export_to_csv(),
        "json": export_to_json(),
        "markdown": export_narratives_to_markdown(),
    }
    return exports
