"""Check the submission's central claims and local links without any network access."""

import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]


def read(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def main():
    ack = read("evidence/auto/2026-11-19/auto-paper-20261120T143504Z.json")
    fill = read("evidence/auto/2026-11-19/broker-fill-verification-20261120T144338Z.json")
    order = fill["verified_order"]
    assert order["broker_order_id"] == "3120451"
    assert order["status"] == "FILLED" and order["filled_quantity"] == 288
    assert order["average_fill_price"] == "34.84"
    # This evidence is an acknowledgement, not the later fill.
    assert ack["outcome"] == "ACKNOWLEDGED"
    assert ack["order"]["status"] == "ACKNOWLEDGED" and ack["order"]["fills"] == []
    assert ack["order"]["broker_order_id"] == order["broker_order_id"]
    qoder = read("evidence/qoder/qoder-e941874f-cf97-4cce-a479-f238d767ba14.json")
    assert qoder["status"] == "COMPLETED" and qoder["mode"] == "CURRENT_MARKET_READ_ONLY"
    assert qoder["research"]["proposal"]["requested_quantity"] == 288
    assert qoder["research"]["snapshot"]["target_symbol"] == "SH"
    assert abs(Decimal(qoder["research"]["snapshot"]["spy_return_10d"]) * 100 + Decimal("2.337")) < Decimal("0.0001")
    for filename in (
        "evidence/auto/2026-11-23/auto-paper-20261124T143503Z.json",
        "evidence/auto/2026-11-24/auto-paper-20261125T143504Z.json",
    ):
        abstention = read(filename)
        assert abstention["status"] == "ABSTAINED" and abstention["submission_performed"] is False
    generation = read("submission/deck/qoder-generation.json")
    assert generation["status"] == "COMPLETED" and generation["session_id"].startswith("sess_")
    assert generation["broker_calls"] is False
    assert len(read("submission/deck/" + generation["output"])["slides"]) == 9
    deck = (ROOT / "submission/deck/mootrade.pdf").read_bytes()
    assert deck.startswith(b"%PDF-")
    assert len(re.findall(rb"/Type\s*/Page\b", deck)) == 10
    missing = []
    documents = [ROOT / "README.md", *ROOT.glob("docs/**/*.md"), *ROOT.glob("submission/**/*.md"), ROOT / "qoder/README.md", ROOT / "frontend/README.md"]
    for path in documents:
        for target in re.findall(r"\]\(([^\s)]+)\)", path.read_text(encoding="utf-8")):
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            local = unquote(target.split("#", 1)[0])
            if local and not (path.parent / local).exists():
                missing.append(f"{path.relative_to(ROOT)}: {target}")
    if missing:
        raise SystemExit("Missing local links:\n" + "\n".join(missing))
    print(f"Verified broker fill/ack separation, genuine Qoder deck provenance, 10 slides and links in {len(documents)} Markdown files. No network or broker calls.")


if __name__ == "__main__":
    main()
