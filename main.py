"""Christmas Day Bitcoin Call: The Best-Reasoned BTC Forecast.

Deterministic, offline program. It builds a tight Bitcoin outlook from
grounded facts as of 7 Dec 2026 and a transparent scenario-weighted model,
then writes the outlook text to entry.txt (the graded artifact, 1-800
characters), plus FORECAST.md and forecast.json, into MAKEFUN_OUTPUT_DIR
when set, else ./output.
"""

import json
import os
import sys

# --- Grounded facts (verified live 7 Dec 2026, ~04:30 UTC) -----------------
SPOT = 47285            # Binance BTC/USDT, 7 Dec 2026
SPOT_SOURCE = "Binance BTC/USDT"
AS_OF = "2026-12-07"
DAY_CHANGE_PCT = 6.5    # 24h
DAY_RANGE_LOW = 43400   # 24h range, approx
DAY_RANGE_HIGH = 47500
WEEKEND_LOW = 40953     # lowest since January 2024
CLOSES = {"2026-12-04": 45500, "2026-12-05": 43079, "2026-12-06": 47201}
RETURN_30D_PCT = -38
RETURN_YTD_PCT = -47

# --- Scenario-weighted model ----------------------------------------------
# Weights sum to 100%. The call is the probability-weighted central value;
# the range spans the bear and bull scenario prices.
SCENARIOS = [
    {
        "name": "bear",
        "weight_pct": 25,
        "price": 42000,
        "driver": "encryption fear deepens, ETF outflows, retest of the "
                  "weekend low near $41,000",
    },
    {
        "name": "base",
        "weight_pct": 50,
        "price": 48000,
        "driver": "encryption fear fades, the washout bounce holds, thin "
                  "holiday liquidity drifts sideways to up",
    },
    {
        "name": "bull",
        "weight_pct": 25,
        "price": 55000,
        "driver": "encryption scare dismissed, dip buyers and ETF inflows "
                  "return into year-end",
    },
]
CONFIDENCE_PCT = 55  # honest: 18 days out, one dominant binary driver

CALL = sum(s["weight_pct"] * s["price"] for s in SCENARIOS) // 100
RANGE_LOW = min(s["price"] for s in SCENARIOS)
RANGE_HIGH = max(s["price"] for s in SCENARIOS)

ENTRY_TEXT = (
    "Bitcoin trades near $47,300 on 7 Dec 2026, up 6.5% in 24 hours after a "
    "washout to $40,953 - its lowest since January 2024 - then a sharp "
    "rebound (closes: 4 Dec $45,500; 5 Dec $43,079; 6 Dec $47,201). It is "
    "down ~38% in 30 days and ~47% year-to-date. The sell-off was driven by "
    "fears that AI advances could break current encryption (Reuters, 7 Dec), "
    "pushing capital toward safer assets. Into year-end, three drivers "
    "matter: whether that encryption fear fades or deepens, thin holiday "
    "liquidity amplifying moves, and ETF flows plus macro rates. My call: "
    "$48,250 on Christmas Day, range $42,000-$55,000, confidence 55%. "
    "Wrong if: the encryption scare triggers fresh ETF outflows and a retest "
    "below $41,000, or holiday liquidity collapses on thin volume."
)


def build_forecast():
    return {
        "spot": SPOT,
        "spot_source": SPOT_SOURCE,
        "as_of": AS_OF,
        "day_change_pct": DAY_CHANGE_PCT,
        "day_range": [DAY_RANGE_LOW, DAY_RANGE_HIGH],
        "weekend_low": WEEKEND_LOW,
        "daily_closes": CLOSES,
        "return_30d_pct": RETURN_30D_PCT,
        "return_ytd_pct": RETURN_YTD_PCT,
        "drivers": [
            "AI-encryption fear (Reuters, 7 Dec 2026): fear AI advances "
            "could crack current encryption drove a flight to safer assets",
            "Thin holiday liquidity into year-end amplifies moves",
            "Spot ETF flows and macro rates",
            "Capitulation washout to $40,953 followed by a sharp bounce",
        ],
        "scenarios": SCENARIOS,
        "call": CALL,
        "call_date": "2026-12-25",
        "range_low": RANGE_LOW,
        "range_high": RANGE_HIGH,
        "confidence_pct": CONFIDENCE_PCT,
    }


def main():
    try:
        os.umask(0o022)
    except Exception:
        pass
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "./output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception as exc:
        print("could not create output dir: %s" % exc, file=sys.stderr)
        out_dir = "./output"
        os.makedirs(out_dir, exist_ok=True)

    forecast = build_forecast()

    # Internal-consistency checks (weights sum to 100, range contains call).
    total_weight = sum(s["weight_pct"] for s in SCENARIOS)
    assert total_weight == 100, "scenario weights must sum to 100"
    assert RANGE_LOW <= CALL <= RANGE_HIGH, "range must contain the call"
    assert 1 <= len(ENTRY_TEXT) <= 800, "entry.txt must be 1-800 chars"

    def write_file(name, content):
        path = os.path.join(out_dir, name)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(content)
        try:
            os.chmod(path, 0o644)
        except Exception:
            pass
        return path

    try:
        write_file("entry.txt", ENTRY_TEXT + "\n")
        write_file("FORECAST.md", "# Christmas Day Bitcoin Call\n\n" + ENTRY_TEXT + "\n")
        write_file("forecast.json", json.dumps(forecast, indent=2) + "\n")
    except Exception as exc:
        print("write failed: %s" % exc, file=sys.stderr)
        # Still exit 0 with whatever was written, per program/v1 guidance.
    print(ENTRY_TEXT)
    print()
    print("Call: $%s on 2026-12-25 | Range: $%s-$%s | Confidence: %s%%"
          % (format(CALL, ","), format(RANGE_LOW, ","),
             format(RANGE_HIGH, ","), CONFIDENCE_PCT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
