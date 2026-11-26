"""Construtor do dashboard local (`seib-dashboard`): arquivos gerados, ausência de rede e rótulo.

O teste usa um JSON sintético mínimo num diretório temporário; nenhum dado real é lido.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from seib.dashboard import build as dashboard

EXTERNAL_URL = re.compile(r"https?://", re.IGNORECASE)
CODE_FILES = ("index.html", "app.js", "styles.css")


def _minimal_data() -> dict:
    cell = {
        "indicator_id": "G01",
        "is_proxy": False,
        "entity_id": "smartfit",
        "universe_role": "universo principal",
        "fiscal_year": 2025,
        "pillar": "G",
        "is_harmonized": True,
        "harmonized_status": "use",
        "value_raw": "3 [membros]",
        "value_normalized": 37.5,
        "unit_normalized": "% do conselho",
        "nature": "calculated",
        "verification_status": "unverified",
        "page": "12",
        "evidence_excerpt": "trecho sintético",
        "version_ids": "v-1",
        "publication_state": "data_only",
        "coverage_status": "confirmed",
        "absence_category": None,
        "score": None,
        "position": None,
    }
    return {
        "schema_version": "1.0.0",
        "generated_at": "2026-01-01T00:00:00+00:00",
        "label": "Ranking ESG preliminar — sintético",
        "scope": "teste",
        "provenance": {"engine_version": "0.0.0", "config_version": "0.0.0"},
        "rules": {"years": [2025], "last_closed_fiscal_year": 2025, "pillar_min_weighted_coverage": 0.5},
        "entities": [{"entity_id": "smartfit", "display_name": "Smart Fit", "universe_role": "universo principal"}],
        "indicators": [
            {
                "indicator_id": "G01",
                "name": "Independência do conselho",
                "pillar": "G",
                "theme": "Conselho",
                "class": "performance",
                "scoring_eligibility": "pillar_score",
                "comparison_type": "higher_is_better",
                "proxies": [],
            }
        ],
        "proxies": [],
        "cells": [cell],
        "indicator_scores": [],
        "pillars": [
            {
                "entity_id": "smartfit",
                "fiscal_year": 2025,
                "pillar": "G",
                "state": "insufficient",
                "score": None,
                "weighted_coverage": 0.0,
                "n_units_total": 1,
                "n_units_scored": 0,
            }
        ],
        "ddq": [],
        "controversies": {"comparability": "não comparável", "events": [], "warnings": []},
        "series": {},
        "absence_summary": [],
        "b3": {"label": "FRE ano-ref", "note": "separado", "cells": [], "indicator_scores": []},
        "in_progress": [],
    }


@pytest.fixture()
def built(tmp_path: Path) -> Path:
    src = tmp_path / "ciclo"
    src.mkdir()
    (src / "dashboard_data.json").write_text(json.dumps(_minimal_data(), ensure_ascii=False), encoding="utf-8")
    (src / "evidence_index.csv").write_text(
        "version_id,entity_id,indicator_id,fiscal_year,doc_type,verifier,version_reason\n"
        "v-1,smartfit,G01,2025,regulatory_filing,,original\n"
        "v-nao-citado,smartfit,G03,2025,regulatory_filing,,original\n",
        encoding="utf-8",
    )
    out = tmp_path / "saida" / "dashboard"
    summary = dashboard.build(src / "dashboard_data.json", out)
    assert summary["extras"] == ["evidence_index.csv"]
    return out


def test_build_writes_the_four_files(built: Path) -> None:
    for name in (*CODE_FILES, "dashboard_data.js"):
        assert (built / name).is_file(), name
        assert (built / name).stat().st_size > 0, name
    assert sorted(p.name for p in built.iterdir()) == sorted((*CODE_FILES, "dashboard_data.js"))


def test_data_enters_as_script_not_fetch(built: Path) -> None:
    text = (built / "dashboard_data.js").read_text(encoding="utf-8")
    assert text.startswith("window.SEIB_DATA = ")
    data = json.loads(text[len("window.SEIB_DATA = ") :].rstrip().rstrip(";"))
    assert data["cells"][0]["value_normalized"] == 37.5  # valor intocado
    assert data["pillars"][0]["score"] is None  # pilar insuficiente continua sem nota
    assert set(data["_extras"]["evidence_index"]) == {"v-1"}  # só version_ids citados
    html = (built / "index.html").read_text(encoding="utf-8")
    assert 'src="dashboard_data.js"' in html and 'src="app.js"' in html and 'href="styles.css"' in html
    js = (built / "app.js").read_text(encoding="utf-8")
    for forbidden in ("fetch(", "XMLHttpRequest", "WebSocket", "sendBeacon", "EventSource", "import("):
        assert forbidden not in js, forbidden


@pytest.mark.parametrize("name", CODE_FILES)
def test_no_external_urls_in_code(built: Path, name: str) -> None:
    assert not EXTERNAL_URL.search((built / name).read_text(encoding="utf-8")), name
    assert not EXTERNAL_URL.search((dashboard.TEMPLATE_DIR / name).read_text(encoding="utf-8")), name


def test_preliminary_label_is_present(built: Path) -> None:
    html = (built / "index.html").read_text(encoding="utf-8")
    js = (built / "app.js").read_text(encoding="utf-8")
    assert "preliminar" in html.lower() and "não validado" in html.lower()
    assert "PRELIMINAR — não validado" in js  # selo de cada painel


def test_template_holds_no_data() -> None:
    names = sorted(p.name for p in dashboard.TEMPLATE_DIR.iterdir() if p.is_file())
    assert names == sorted(CODE_FILES)  # nenhum dashboard_data.js nem JSON em src/


def test_missing_or_invalid_data_is_reported(tmp_path: Path) -> None:
    with pytest.raises(dashboard.DashboardBuildError):
        dashboard.build(tmp_path / "nao_existe.json", tmp_path / "out")
    bad = tmp_path / "ruim.json"
    bad.write_text("[1, 2", encoding="utf-8")
    with pytest.raises(dashboard.DashboardBuildError):
        dashboard.build(bad, tmp_path / "out")
    assert dashboard.main(["--data", str(tmp_path / "nao_existe.json"), "--out", str(tmp_path / "out")]) == 2


def test_cli_builds_without_extras(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    src = tmp_path / "dashboard_data.json"
    src.write_text(json.dumps(_minimal_data(), ensure_ascii=False), encoding="utf-8")
    assert dashboard.main(["--data", str(src), "--no-extras"]) == 0
    out = tmp_path / "dashboard"
    assert (out / "index.html").is_file()
    assert "_extras" not in (out / "dashboard_data.js").read_text(encoding="utf-8")
    assert "sem rede" in capsys.readouterr().out


def test_theme_panel_never_turns_absence_into_a_value() -> None:
    """Painel por tema (decisão do usuário, 2026-11-17): só a linha harmonizada com `use` é valor;
    ausência aparece com a categoria, nunca como número."""
    from seib.dashboard.theme_panel import cell_view, render_theme_panel

    use = {
        "is_harmonized": True,
        "harmonized_status": "use",
        "value_normalized": 37.5,
        "unit_normalized": "% do conselho",
    }
    assert cell_view([use]) == ("value", "37,5 % do conselho")
    excl = {
        "is_harmonized": True,
        "harmonized_status": "exclude",
        "value_normalized": 3.0,
        "absence_category": "not_disclosed",
    }
    assert cell_view([excl]) == ("absence", "not_disclosed")
    assert cell_view([{"is_harmonized": False, "value_normalized": 9.0}]) == ("absence", "not_comparable")
    assert cell_view([]) == ("nodata", None)
    data = {
        "label": "teste",
        "rules": {"last_closed_fiscal_year": 2025},
        "entities": [
            {"entity_id": "a", "display_name": "A", "universe_role": "universo principal"},
            {"entity_id": "b", "display_name": "B", "universe_role": "universo principal"},
        ],
        "indicators": [
            {
                "indicator_id": "G01",
                "name": "Independência",
                "pillar": "G",
                "theme": "Conselho",
                "scoring_eligibility": "pillar_score",
            }
        ],
        "cells": [
            dict(use, indicator_id="G01", entity_id="a", fiscal_year=2025),
            dict(excl, indicator_id="G01", entity_id="b", fiscal_year=2025),
        ],
    }
    md = render_theme_panel(data, years=[2025])
    assert "37,5 % do conselho" in md and "*não divulga*" in md and "1 de 2 com valor comparável" in md
    assert "PRELIMINAR" in md
