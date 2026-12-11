"""Revenue cycle KPI calculations used by the dashboard (kept separate so they can be tested)."""
import pandas as pd

CARC_DESCRIPTIONS = {
    "CO-16": "Claim lacks information or has submission/billing errors",
    "CO-97": "Service included in payment for another service (bundling)",
    "CO-45": "Charge exceeds fee schedule / contracted amount",
    "CO-151": "Payer deems information does not support this many services",
    "PR-1": "Deductible amount (patient responsibility)",
    "CO-50": "Not deemed medically necessary by the payer",
}


def kpis(df: pd.DataFrame) -> dict:
    """Headline KPIs for a filtered claims frame."""
    total = len(df)
    denied = int((df["status"] == "Denied").sum())
    paid = df[df["status"] == "Paid"]
    return {
        "claims": total,
        "denied": denied,
        "denial_rate": denied / total if total else 0.0,
        "billed": float(df["billed_amount"].sum()),
        "allowed": float(df["allowed_amount"].sum()),
        "paid": float(df["paid_amount"].sum()),
        "avg_days_to_pay": float(paid["days_to_pay"].mean()) if len(paid) else 0.0,
    }


def denial_rate_by_payer(df: pd.DataFrame) -> pd.DataFrame:
    out = (
        df.assign(denied=df["status"].eq("Denied"))
        .groupby("payer", as_index=False)
        .agg(claims=("claim_id", "count"), denied=("denied", "sum"))
    )
    out["denial_rate"] = out["denied"] / out["claims"]
    return out.sort_values("denial_rate", ascending=False, ignore_index=True)


def top_denial_reasons(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    d = df[df["status"] == "Denied"]
    out = d.groupby("denial_reason", as_index=False).agg(
        denials=("claim_id", "count"), billed_at_risk=("billed_amount", "sum")
    )
    out["description"] = out["denial_reason"].map(CARC_DESCRIPTIONS).fillna("")
    return out.sort_values("denials", ascending=False, ignore_index=True).head(n)


def monthly_trend(df: pd.DataFrame) -> pd.DataFrame:
    m = df.assign(month=df["service_date"].dt.to_period("M").dt.to_timestamp(),
                  denied=df["status"].eq("Denied"))
    out = m.groupby("month", as_index=False).agg(
        claims=("claim_id", "count"), denied=("denied", "sum"),
        avg_days_to_pay=("days_to_pay", "mean"),
    )
    out["denial_rate"] = out["denied"] / out["claims"]
    return out


def outreach_queue(df: pd.DataFrame) -> pd.DataFrame:
    cols = ["claim_id", "member_id", "provider_id", "payer", "service_date",
            "billed_amount", "allowed_amount", "denial_reason"]
    return df.loc[df["status"] == "Denied", cols].sort_values("billed_amount", ascending=False)
