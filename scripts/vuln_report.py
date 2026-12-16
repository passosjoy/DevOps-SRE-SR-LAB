#!/usr/bin/env python3
"""
vuln_report.py - Consolida relatórios de vulnerabilidades (exemplo didático).

Suporta um formato JSON simplificado (sample-input.json) e gera:
- resumo por severidade
- lista priorizada
- saída em Markdown ou JSON

Uso:
  python scripts/vuln_report.py --input scripts/sample-vuln-input.json --format markdown --output report.md
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SEVERITY_ORDER = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "UNKNOWN": 4}


def load_findings(path: str) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    findings = data.get("findings", [])
    normalized = []
    for f in findings:
        normalized.append({
            "id": f.get("id", "N/A"),
            "package": f.get("package", "N/A"),
            "version": f.get("version", "N/A"),
            "severity": str(f.get("severity", "UNKNOWN")).upper(),
            "fix_version": f.get("fix_version"),
            "source": f.get("source", "unknown"),
            "title": f.get("title", ""),
        })
    return normalized


def sort_findings(findings: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(findings, key=lambda f: (SEVERITY_ORDER.get(f["severity"], 99), f["package"], f["id"]))


def render_markdown(findings: list[dict[str, Any]], source_file: str) -> str:
    counts = Counter(f["severity"] for f in findings)
    total = len(findings)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    lines = []
    lines.append(f"# Relatório de Vulnerabilidades")
    lines.append("")
    lines.append(f"- Gerado em: `{now}`")
    lines.append(f"- Fonte: `{source_file}`")
    lines.append(f"- Total: **{total}**")
    lines.append("")
    lines.append("## Resumo por severidade")
    lines.append("")
    for sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"]:
        if counts.get(sev):
            lines.append(f"- **{sev}**: {counts[sev]}")
    if not findings:
        lines.append("- Nenhum achado.")
    lines.append("")
    lines.append("## Achados (priorizados)")
    lines.append("")
    lines.append("| Severidade | ID | Pacote | Versão | Fix | Fonte | Título |")
    lines.append("|---|---|---|---|---|---|---|")
    for f in sort_findings(findings):
        lines.append(
            f"| {f['severity']} | {f['id']} | {f['package']} | {f['version']} | {f.get('fix_version') or '-'} | {f['source']} | {f['title']} |"
        )
    lines.append("")
    lines.append("## Próximas ações (sugestão)")
    lines.append("")
    lines.append("1. Corrigir CRITICAL/HIGH com fix disponível.")
    lines.append("2. Rebuild da imagem e rescan.")
    lines.append("3. Registrar exceção (com prazo e dono) apenas se não houver fix e houver mitigação.")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Consolida relatório de vulnerabilidades")
    parser.add_argument("--input", required=True, help="Arquivo JSON de entrada")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--output", help="Arquivo de saída (default: stdout)")
    args = parser.parse_args()

    findings = load_findings(args.input)
    if args.format == "json":
        payload = {
            "total": len(findings),
            "by_severity": dict(Counter(f["severity"] for f in findings)),
            "findings": sort_findings(findings),
        }
        out = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    else:
        out = render_markdown(findings, args.input)

    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
