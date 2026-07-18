from __future__ import annotations

"""Position sizing: fixed-fractional (1-2% rule) and Kelly.

We use QUARTER Kelly by default (alpha=0.25) — Full Kelly drawdown is brutal.
"""

from dataclasses import dataclass


@dataclass
class SizingResult:
    qty: float
    dollar_risk: float
    kelly_pct: float | None
    fractional_kelly_pct: float | None
    method: str
    notes: list[str]


def fixed_fractional(
    *, account_value_usd: float, entry_price: float, stop_price: float,
    account_risk_pct: float = 0.01,
) -> SizingResult:
    if entry_price <= stop_price:
        raise ValueError("entry must be > stop for a long")
    dollar_risk = account_value_usd * account_risk_pct
    risk_per_share = entry_price - stop_price
    qty = dollar_risk / risk_per_share if risk_per_share > 0 else 0
    return SizingResult(
        qty=qty, dollar_risk=dollar_risk,
        kelly_pct=None, fractional_kelly_pct=None,
        method="fixed_fractional",
        notes=[f"risk_per_share={risk_per_share:.2f}", f"account_risk_pct={account_risk_pct:.3f}"],
    )


def kelly(
    *, account_value_usd: float, entry_price: float, stop_price: float,
    win_rate: float, win_loss_ratio: float,
    kelly_fraction: float = 0.25,
) -> SizingResult:
    if not 0 < win_rate < 1:
        raise ValueError("win_rate must be in (0,1)")
    if win_loss_ratio <= 0:
        raise ValueError("win_loss_ratio must be > 0")

    kelly_pct = win_rate - (1 - win_rate) / win_loss_ratio
    fk = max(kelly_pct * kelly_fraction, 0.0)
    dollar_risk = account_value_usd * fk
    risk_per_share = entry_price - stop_price
    qty = dollar_risk / risk_per_share if risk_per_share > 0 else 0
    notes = [
        f"full_kelly={kelly_pct:.3f}",
        f"fraction={kelly_fraction:.2f}",
    ]
    if kelly_pct <= 0:
        notes.append("edge is negative or zero — position size = 0")
    return SizingResult(
        qty=qty, dollar_risk=dollar_risk,
        kelly_pct=kelly_pct, fractional_kelly_pct=fk,
        method=f"{kelly_fraction:.2f}_kelly",
        notes=notes,
    )
