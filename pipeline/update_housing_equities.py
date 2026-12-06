#!/usr/bin/env python3
"""US Housing vs. Equities Observatory — Monthly Quantitative Data Pipeline.

Pure Python 3 stdlib (zero external dependencies) so GitHub Actions ubuntu-latest
can run automated monthly refreshes via `python pipeline/update_housing_equities.py`.
Gracefully falls back to `pipeline/curated_overrides.json` when offline or when a
particular FRED series is temporarily unavailable.
"""

from __future__ import annotations

import csv
import datetime as dt
import io
import json
import math
import ssl
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
PIPELINE_DIR = ROOT / "pipeline"
DATA_DIR = ROOT / "data"
VINTAGES_DIR = DATA_DIR / "vintages"

CONFIG_PATH = PIPELINE_DIR / "indicators_config.json"
OVERRIDES_PATH = PIPELINE_DIR / "curated_overrides.json"
LATEST_PATH = DATA_DIR / "latest.json"
HISTORY_PATH = DATA_DIR / "history.json"
VINTAGES_INDEX_PATH = VINTAGES_DIR / "index.json"

USER_AGENT = "US-Housing-Equities-Observatory/1.0 (https://github.com/AIfinanceplus/us-housing-equities-observatory)"


def _build_ssl_context() -> ssl.SSLContext:
    cafile = Path("/etc/ssl/cert.pem")
    if cafile.exists():
        return ssl.create_default_context(cafile=str(cafile))
    return ssl.create_default_context()


SSL_CONTEXT = _build_ssl_context()


def fetch_url(url: str, timeout: int = 10) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CONTEXT) as resp:
            if getattr(resp, "status", 200) != 200:
                return None
            return resp.read().decode("utf-8", errors="replace")
    except Exception:
        try:
            proc = subprocess.run(
                ["curl", "-fsSL", "--max-time", str(timeout), "-A", USER_AGENT, url],
                capture_output=True,
                text=True,
                timeout=timeout + 2,
                check=False,
            )
            if proc.returncode == 0 and proc.stdout:
                return proc.stdout
        except Exception:
            pass
        return None


def fetch_fred_series(series_id: str, start_date: str = "2020-01-01") -> list[dict[str, Any]]:
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={start_date}"
    text = fetch_url(url, timeout=12)
    if not text:
        return []
    rows: list[dict[str, Any]] = []
    reader = csv.reader(io.StringIO(text))
    header = next(reader, None)
    if not header or len(header) < 2:
        return []
    for row in reader:
        if len(row) < 2:
            continue
        date_str, val_str = row[0].strip(), row[1].strip()
        if not date_str or val_str in ("", ".", "NA", "NaN"):
            continue
        try:
            val = float(val_str)
            if math.isfinite(val):
                rows.append({"date": date_str, "value": val})
        except ValueError:
            continue
    return rows


def compute_yoy_from_monthly(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_ym = {r["date"][:7]: r["value"] for r in rows}
    out: list[dict[str, Any]] = []
    for r in rows:
        ym = r["date"][:7]
        try:
            y, m = int(ym[:4]), int(ym[5:7])
        except ValueError:
            continue
        prev_ym = f"{y - 1:04d}-{m:02d}"
        if prev_ym in by_ym and by_ym[prev_ym] > 0:
            yoy = round((r["value"] / by_ym[prev_ym] - 1.0) * 100.0, 2)
            out.append({"date": r["date"], "value": yoy})
    return out


def compute_scenarios(ratio: float, mtg_30y: float, real_hpi_yoy: float) -> list[dict[str, Any]]:
    # Dynamic probability shifts smoothly with live ratio & mortgage rate while preserving baseline 45/22/18/15 at (22.04, 7.21)
    rate_relief = max(-8, min(8, round((7.21 - mtg_30y) * 5.0)))
    p_base = max(32, min(55, 45 + (rate_relief // 2)))
    p_ai = max(14, min(30, 22 - (rate_relief // 2)))
    p_crack = max(12, min(28, 18 + (2 if ratio > 22.5 else 0)))
    p_stag = max(8, 100 - (p_base + p_ai + p_crack))

    return [
        {
            "id": "grinding_convergence",
            "prob": p_base,
            "name_zh": "情景 1｜温和收敛（当前基准）",
            "name_en": "Scenario 1 | Grinding Convergence (Base)",
            "ratio_2029": "19.8×",
            "spx_3y": "+16%",
            "hpi_3y": "+12%",
            "mtg_2028": "6.15%",
            "reit_3y": "+34%",
            "playbook_zh": "12月加息至4.25%后于27H2温和降息，2028年房贷跌破6.25%解冻换房；超配公募REITs与机构MBS，右侧加仓XHB。",
            "playbook_en": "Hike to 4.25% in Dec, gentle cuts from 27H2 push mortgages below 6.25% in 2028; overweight REITs & Agency MBS, stage XHB."
        },
        {
            "id": "ai_high_rstar",
            "prob": p_ai,
            "name_zh": "情景 2｜AI 高 r* 续牛分化",
            "name_en": "Scenario 2 | AI High-r* Bifurcation",
            "ratio_2029": "23.8×",
            "spx_3y": "+38%",
            "hpi_3y": "+5%",
            "mtg_2028": "7.10%",
            "reit_3y": "+28%",
            "playbook_zh": "AI TFP 持续跃升维持 5%+ 长债，传统住宅继续量缩横盘；聚焦 AI 算力龙头与数据中心 REITs (EQIX/DLR)。",
            "playbook_en": "AI TFP boom keeps 10Y yields above 5%, capping traditional housing; stay overweight AI mega-caps and Data Center REITs."
        },
        {
            "id": "ai_crack_baton",
            "prob": p_crack,
            "name_zh": "情景 3｜2000 式 AI 降温交棒",
            "name_en": "Scenario 3 | 2000-Style AI Crack Baton Pass",
            "ratio_2029": "15.5×",
            "spx_3y": "-12%",
            "hpi_3y": "+18%",
            "mtg_2028": "5.55%",
            "reit_3y": "+38%",
            "playbook_zh": "云巨头削减 Capex 引发科技估值回撤，居民 28.1% 低 LTV 安然无恙，联储急降息带动房贷破 5.6% 引爆地产全面接棒。",
            "playbook_en": "Hyperscaler capex cut triggers tech drawdown while clean household credit lets fast Fed cuts ignite a 2000-style housing rally."
        },
        {
            "id": "energy_stagflation",
            "prob": p_stag,
            "name_zh": "情景 4｜能源滞胀重压",
            "name_en": "Scenario 4 | Energy Stagflation Squeeze",
            "ratio_2029": "19.2×",
            "spx_3y": "-6%",
            "hpi_3y": "+4%",
            "mtg_2028": "7.85%",
            "reit_3y": "+6%",
            "playbook_zh": "油价飙升逼出 5.0% 政策利率与近 8% 房贷；股房双双承压，唯一赢家为黄金、能源期权与 TIPS 通胀保值债。",
            "playbook_en": "Oil shock forces 5.0% Fed Funds and ~8% mortgages; equities and housing both lag gold, energy, and TIPS."
        }
    ]


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    VINTAGES_DIR.mkdir(parents=True, exist_ok=True)

    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    overrides = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))

    prev_latest: dict[str, Any] = {}
    if LATEST_PATH.exists():
        try:
            prev_latest = json.loads(LATEST_PATH.read_text(encoding="utf-8"))
        except Exception:
            prev_latest = {}
    prev_map = {ind["id"]: ind for ind in prev_latest.get("indicators", [])}

    now_utc = dt.datetime.now(dt.timezone.utc)
    vintage_id = overrides.get("vintage") or now_utc.strftime("%Y-%m")
    cutoff_date = overrides.get("cutoff_date") or now_utc.strftime("%Y-%m-%d")

    live_fred_series: dict[str, list[dict[str, Any]]] = {}
    fred_ids = {
        ind["fred_series"]
        for ind in config["indicators"]
        if ind.get("fred_series")
    } | {"CPIAUCSL"}

    for fid in sorted(fred_ids):
        rows = fetch_fred_series(fid, start_date="2020-01-01")
        if rows:
            live_fred_series[fid] = rows

    live_fred_count = 0
    history_out: dict[str, list[dict[str, Any]]] = {}
    indicators_out: list[dict[str, Any]] = []

    ov_inds = overrides.get("indicators", {})
    ov_ctx = overrides.get("macro_context", {})

    # First pass: resolve base indicators
    resolved: dict[str, dict[str, Any]] = {}
    for cfg in config["indicators"]:
        iid = cfg["id"]
        ov = ov_inds.get(iid, {})
        prec = int(cfg.get("precision", 2))
        hist = list(ov.get("history", []))
        actual = float(ov.get("actual", 0.0))
        actual_date = ov.get("actual_date", cutoff_date)
        source_mode = "curated_institutional"

        fid = cfg.get("fred_series")
        if fid and fid in live_fred_series and live_fred_series[fid]:
            rows = live_fred_series[fid]
            scale = float(cfg.get("fred_scale", 1.0))
            last = rows[-1]
            cand_val = round(last["value"] * scale, prec)
            cand_date = last["date"]
            if cand_date >= actual_date:
                actual = cand_val
                actual_date = cand_date
                hist = [
                    {"date": r["date"][:7], "value": round(r["value"] * scale, prec)}
                    for r in rows[-24:]
                ]
                source_mode = "fred_live_csv"
                live_fred_count += 1

        prior_fc = float(
            prev_map[iid]["next_forecast"]
            if iid in prev_map and prev_map[iid].get("next_forecast") is not None and prev_latest.get("meta", {}).get("vintage") != vintage_id
            else ov.get("prior_forecast", actual)
        )
        next_fc = float(ov.get("next_forecast", actual))
        variance = round(actual - prior_fc, prec)
        z_surprise = float(ov.get("z_surprise", 0.0))

        item = {
            **cfg,
            "actual": round(actual, prec),
            "actual_date": actual_date,
            "prior_forecast": round(prior_fc, prec),
            "variance": variance,
            "next_forecast": round(next_fc, prec),
            "z_surprise": round(z_surprise, 2),
            "new_release": (iid in prev_map and prev_map[iid].get("actual_date") != actual_date),
            "source_mode": source_mode,
            "reason_zh": ov.get("reason_zh", ""),
            "reason_en": ov.get("reason_en", ""),
        }
        resolved[iid] = item
        history_out[iid] = hist

    # Second pass: recompute derived indicators if live FRED updated inputs
    if resolved["sp500"]["source_mode"] == "fred_live_csv" or resolved["cs_hpi"]["source_mode"] == "fred_live_csv":
        ratio_val = round(resolved["sp500"]["actual"] / max(1.0, resolved["cs_hpi"]["actual"]), 2)
        resolved["sp_hpi_ratio"]["actual"] = ratio_val
        resolved["sp_hpi_ratio"]["variance"] = round(ratio_val - resolved["sp_hpi_ratio"]["prior_forecast"], 2)
        resolved["sp_hpi_ratio"]["actual_date"] = max(resolved["sp500"]["actual_date"], resolved["cs_hpi"]["actual_date"])
        resolved["sp_hpi_ratio"]["source_mode"] = "derived_live"

    if "CSUSHPINSA" in live_fred_series:
        cs_yoy = compute_yoy_from_monthly(live_fred_series["CSUSHPINSA"])
        if cs_yoy and cs_yoy[-1]["date"] >= resolved["cs_yoy_nom"]["actual_date"]:
            nom_val = round(cs_yoy[-1]["value"], 1)
            resolved["cs_yoy_nom"]["actual"] = nom_val
            resolved["cs_yoy_nom"]["variance"] = round(nom_val - resolved["cs_yoy_nom"]["prior_forecast"], 1)
            resolved["cs_yoy_nom"]["actual_date"] = cs_yoy[-1]["date"]
            resolved["cs_yoy_nom"]["source_mode"] = "derived_live"

    cpi_yoy_latest = float(ov_ctx.get("cpi_yoy", 3.7))
    if "CPIAUCSL" in live_fred_series:
        cpi_yoy = compute_yoy_from_monthly(live_fred_series["CPIAUCSL"])
        if cpi_yoy:
            cpi_yoy_latest = round(cpi_yoy[-1]["value"], 1)

    if resolved["cs_yoy_nom"]["source_mode"] == "derived_live":
        real_val = round(resolved["cs_yoy_nom"]["actual"] - cpi_yoy_latest, 1)
        resolved["cs_yoy_real"]["actual"] = real_val
        resolved["cs_yoy_real"]["variance"] = round(real_val - resolved["cs_yoy_real"]["prior_forecast"], 1)
        resolved["cs_yoy_real"]["source_mode"] = "derived_live"

    if resolved["mortgage_30y"]["source_mode"] == "fred_live_csv" or resolved["ust_10y"]["source_mode"] == "fred_live_csv":
        spr = round((resolved["mortgage_30y"]["actual"] - resolved["ust_10y"]["actual"]) * 100.0, 0)
        resolved["mbs_spread"]["actual"] = spr
        resolved["mbs_spread"]["variance"] = round(spr - resolved["mbs_spread"]["prior_forecast"], 0)
        resolved["mbs_spread"]["source_mode"] = "derived_live"
        wedge = round((resolved["mortgage_30y"]["actual"] - 4.0) * 100.0, 0)
        resolved["lockin_wedge"]["actual"] = wedge
        resolved["lockin_wedge"]["variance"] = round(wedge - resolved["lockin_wedge"]["prior_forecast"], 0)
        resolved["lockin_wedge"]["source_mode"] = "derived_live"

    for cfg in config["indicators"]:
        indicators_out.append(resolved[cfg["id"]])

    top_surprises = [
        ind["id"]
        for ind in sorted(indicators_out, key=lambda x: abs(x["z_surprise"]), reverse=True)[:5]
    ]

    latest_payload = {
        "meta": {
            "vintage": vintage_id,
            "updated_at_utc": now_utc.strftime("%Y-%m-%d %H:%M UTC"),
            "cutoff_date": cutoff_date,
            "indicator_count": len(indicators_out),
            "live_fred_count": live_fred_count,
            "cpi_yoy_ref": cpi_yoy_latest,
            "framework": "Cross-Asset Quantitative Observatory · S&P 500 vs US Housing (Goldman Sachs GIR Framework)"
        },
        "pillars": config["pillars"],
        "models": config["models"],
        "ratio_history": overrides.get("ratio_history", []),
        "telemetry": {
            "unfreeze_threshold": {
                "ust_10y": resolved["ust_10y"]["actual"],
                "mbs_spread_bp": resolved["mbs_spread"]["actual"],
                "mortgage_30y": resolved["mortgage_30y"]["actual"],
                "lockin_lt5": resolved["lockin_lt5"]["actual"],
                "unfreeze_target_mtg": 6.25
            },
            "scenarios_2027_2029": compute_scenarios(
                resolved["sp_hpi_ratio"]["actual"],
                resolved["mortgage_30y"]["actual"],
                resolved["cs_yoy_real"]["actual"],
            )
        },
        "top_surprises": top_surprises,
        "indicators": indicators_out,
    }

    LATEST_PATH.write_text(json.dumps(latest_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    HISTORY_PATH.write_text(json.dumps(history_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    vintage_file = VINTAGES_DIR / f"{vintage_id}.json"
    vintage_file.write_text(json.dumps(latest_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    vintages_list = sorted(
        [p.stem for p in VINTAGES_DIR.glob("*.json") if p.name != "index.json"],
        reverse=True,
    )
    VINTAGES_INDEX_PATH.write_text(
        json.dumps({"vintages": vintages_list, "latest": vintage_id}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {LATEST_PATH} (vintage={vintage_id}, indicators={len(indicators_out)}, live_fred={live_fred_count})")


if __name__ == "__main__":
    main()
