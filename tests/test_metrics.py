import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from metrics import denial_rate_by_payer, kpis, monthly_trend, outreach_queue, top_denial_reasons  # noqa: E402


@pytest.fixture
def claims():
    return pd.DataFrame({
        "claim_id": ["c1", "c2", "c3", "c4"],
        "member_id": ["m1", "m2", "m3", "m4"],
        "provider_id": ["p1"] * 4,
        "payer": ["A", "A", "B", "B"],
        "service_date": pd.to_datetime(["2025-01-05", "2025-01-20", "2025-02-01", "2025-02-15"]),
        "billed_amount": [100.0, 200.0, 300.0, 400.0],
        "allowed_amount": [80.0, 0.0, 250.0, 0.0],
        "paid_amount": [70.0, 0.0, 240.0, 0.0],
        "status": ["Paid", "Denied", "Paid", "Denied"],
        "denial_reason": [None, "CO-16", None, "CO-16"],
        "days_to_pay": [10.0, None, 20.0, None],
    })


def test_kpis(claims):
    k = kpis(claims)
    assert k["claims"] == 4
    assert k["denial_rate"] == 0.5
    assert k["paid"] == 310.0
    assert k["avg_days_to_pay"] == 15.0  # paid claims only


def test_kpis_empty_frame(claims):
    assert kpis(claims.iloc[0:0])["denial_rate"] == 0.0


def test_denial_rate_by_payer(claims):
    out = denial_rate_by_payer(claims).set_index("payer")
    assert out.loc["A", "denial_rate"] == 0.5
    assert out.loc["B", "denied"] == 1


def test_top_denial_reasons(claims):
    out = top_denial_reasons(claims)
    assert out.loc[0, "denial_reason"] == "CO-16"
    assert out.loc[0, "denials"] == 2
    assert out.loc[0, "billed_at_risk"] == 600.0
    assert "billing" in out.loc[0, "description"]


def test_monthly_trend(claims):
    out = monthly_trend(claims)
    assert out["claims"].tolist() == [2, 2]
    assert out["denial_rate"].tolist() == [0.5, 0.5]


def test_outreach_queue_sorted_by_billed(claims):
    assert outreach_queue(claims)["claim_id"].tolist() == ["c4", "c2"]


def test_demo_data_contract():
    path = Path(__file__).resolve().parents[1] / "data" / "sample" / "claims_demo.csv"
    df = pd.read_csv(path)
    assert {"claim_id", "payer", "status", "billed_amount", "days_to_pay"} <= set(df.columns)
    assert df["claim_id"].is_unique
    assert set(df["status"]) <= {"Paid", "Denied"}
    assert (df["allowed_amount"] <= df["billed_amount"]).all()
