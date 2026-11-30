"""Check pallet height and weight against planning maxima."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

# Common warehouse / trailer planning figures, not a legal pallet rating.
DEFAULT_MAX_HEIGHT_CM = Decimal("180")
DEFAULT_MAX_WEIGHT_KG = Decimal("1000")

ALIASES = {
    "id": ("pallet", "pallet_id", "pallet_no", "sscc", "id"),
    "sku": ("sku", "item", "item_code"),
    "height": ("height", "height_cm", "h", "ht"),
    "weight": ("weight", "kg", "gross", "gross_kg", "weight_kg"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    pallet: str
    message: str

    def line(self) -> str:
        who = self.pallet or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None = None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(explicit.lower().replace(" ", "_"))
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def audit(
    path: Path,
    *,
    max_height: Decimal = DEFAULT_MAX_HEIGHT_CM,
    max_weight: Decimal = DEFAULT_MAX_WEIGHT_KG,
    height_col: str | None = None,
    weight_col: str | None = None,
) -> tuple[list[Finding], dict]:
    if max_height <= 0 or max_weight <= 0:
        raise ValueError("max-height and max-weight must be positive")
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_id = _col(headers, ALIASES["id"])
        c_sku = _col(headers, ALIASES["sku"])
        c_h = _col(headers, ALIASES["height"], height_col)
        c_w = _col(headers, ALIASES["weight"], weight_col)
        if c_h is None and c_w is None:
            raise ValueError(f"{path}: need a height and/or weight column")
        findings: list[Finding] = []
        rows = 0
        for i, rec in enumerate(reader, start=1):
            rows += 1
            pid = ((rec.get(c_id) or "").strip() if c_id else "") or (
                (rec.get(c_sku) or "").strip() if c_sku else ""
            ) or f"row {i}"
            try:
                height = _dec(rec.get(c_h) if c_h else None)
                weight = _dec(rec.get(c_w) if c_w else None)
            except ValueError as e:
                findings.append(Finding("error", "bad-number", pid, f"row {i}: {e}"))
                continue
            if c_h:
                if height is None:
                    findings.append(Finding("error", "missing-height", pid, f"row {i}: height is empty"))
                elif height <= 0:
                    findings.append(Finding("error", "bad-height", pid, f"row {i}: height must be positive"))
                elif height > max_height:
                    findings.append(
                        Finding(
                            "error",
                            "over-height",
                            pid,
                            f"row {i}: height {height} cm exceeds planning maximum {max_height} cm",
                        )
                    )
            if c_w:
                if weight is None:
                    findings.append(Finding("error", "missing-weight", pid, f"row {i}: weight is empty"))
                elif weight <= 0:
                    findings.append(Finding("error", "bad-weight", pid, f"row {i}: weight must be positive"))
                elif weight > max_weight:
                    findings.append(
                        Finding(
                            "error",
                            "over-weight",
                            pid,
                            f"row {i}: weight {weight} kg exceeds planning maximum {max_weight} kg",
                        )
                    )
        summary = {
            "rows": rows,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
