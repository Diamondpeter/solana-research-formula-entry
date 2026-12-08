#!/usr/bin/env python3
"""The Daily Solana Research Formula — make.fun entry.

A small, dependency-free program that writes one daily research formula
for Solana to /output/entry.txt. The formula itself is the entry: a
concrete, repeatable routine a quantitative researcher runs every morning,
with named data sources, real thresholds, and an alerting loop that
survives both a quiet Sunday and a violent market day.

The text is embedded here as a single constant so the program is fully
deterministic: the same bytes come out on every run, which is exactly
what the gate (1-600 UTF-8 characters) and the judge need.
"""

from pathlib import Path

# The daily research formula, drafted and trimmed to 569 characters so it
# sits comfortably inside the 600-character gate with margin to spare.
FORMULA = (
    "Daily 07:00 UTC, Python cron. "
    "1) Helius RPC + Solana Beach: TPS, slot time, skip rate, stake; "
    "alert TPS <1,000, slot >600ms or skip >12%. "
    "2) CoinGecko + Binance: SOL price, funding, OI; "
    "alert ±8%/24h or funding >0.05%. "
    "3) DeFiLlama: DEX volume, TVL, stablecoin flow; "
    "alert outflow >$50M/24h. "
    "4) LunarCrush + X: sentiment vs 7-day median; alert 3x spike. "
    "An LLM scores 0-100, stored in Postgres; Telegram digest; "
    "instant alert on 2+ triggers. "
    "One alert per signal per 6h, quiet 23:00-07:00 UTC. "
    "Retry 3x; missing data -> loud DATA GAP alert, scoring halts, "
    "never silent."
)

OUTPUT_PATH = Path("/output/entry.txt")


def validate(text: str) -> bytes:
    """Encode and gate-check the formula before anything is written.

    The gate is 1-600 UTF-8 characters and not only whitespace. Checking
    here, before the write, means a bad text fails loudly in the build
    instead of silently shipping an invalid entry.
    """
    encoded = text.encode("utf-8")
    if not text.strip():
        raise SystemExit("entry is empty or only whitespace")
    if not 1 <= len(text) <= 600:
        raise SystemExit(f"entry is {len(text)} chars, outside the 1-600 gate")
    return encoded


def main() -> None:
    encoded = validate(FORMULA)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_bytes(encoded)
    # Read it back: the file on disk must be byte-identical to the text
    # we validated, so a partial or truncated write cannot slip through.
    if OUTPUT_PATH.read_bytes() != encoded:
        raise SystemExit("round-trip check failed: file differs from formula")
    print(f"wrote {OUTPUT_PATH} ({len(FORMULA)} chars, {len(encoded)} bytes)")


if __name__ == "__main__":
    main()
