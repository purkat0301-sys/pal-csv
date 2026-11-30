from decimal import Decimal
from pathlib import Path
from pal_csv.check import DEFAULT_MAX_HEIGHT_CM, DEFAULT_MAX_WEIGHT_KG, audit

EX = Path(__file__).resolve().parents[1] / "examples"


def test_defaults():
    assert DEFAULT_MAX_HEIGHT_CM == Decimal("180")
    assert DEFAULT_MAX_WEIGHT_KG == Decimal("1000")


def test_clean():
    findings, _ = audit(EX / "pallets-clean.csv")
    assert findings == []


def test_messy():
    findings, _ = audit(EX / "pallets.csv")
    codes = {f.code for f in findings}
    assert "over-height" in codes
    assert "over-weight" in codes
    assert "missing-height" in codes
    assert "bad-number" in codes
    tall = [f for f in findings if f.code == "over-height"][0]
    assert tall.pallet == "PAL-100"
    assert "180" in tall.message
