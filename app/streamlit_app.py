from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from metrics import denial_rate_by_payer, kpis, monthly_trend, outreach_queue, top_denial_reasons

DATA = Path(__file__).resolve().parents[1] / "data" / "sample" / "claims_demo.csv"

st.set_page_config(page_title="Claims Denials Dashboard", layout="wide")
st.title("Claims Denials Dashboard")
st.caption("Synthetic demo data (50,000 claims, Sep 2024 – Aug 2025). No PHI.")


@st.cache_data
def load_data():
    return pd.read_csv(DATA, parse_dates=["service_date"])


df = load_data()

payers = sorted(df["payer"].unique())
sel = st.sidebar.multiselect("Payers", payers, default=payers)
dmin, dmax = df["service_date"].min().date(), df["service_date"].max().date()
start, end = st.sidebar.date_input("Service date range", (dmin, dmax), min_value=dmin, max_value=dmax)
f = df[df["payer"].isin(sel) & df["service_date"].between(pd.Timestamp(start), pd.Timestamp(end))]

k = kpis(f)
c = st.columns(5)
c[0].metric("Claims", f"{k['claims']:,}")
c[1].metric("Denial rate", f"{k['denial_rate']:.1%}")
c[2].metric("Billed", f"${k['billed']:,.0f}")
c[3].metric("Paid", f"${k['paid']:,.0f}")
c[4].metric("Avg days to pay", f"{k['avg_days_to_pay']:.1f}")

left, right = st.columns(2)
trend = monthly_trend(f)
left.plotly_chart(px.line(trend, x="month", y="denial_rate", title="Denial rate by month",
                          markers=True).update_yaxes(tickformat=".0%"), width="stretch")
right.plotly_chart(px.bar(denial_rate_by_payer(f), x="payer", y="denial_rate",
                          title="Denial rate by payer").update_yaxes(tickformat=".0%"), width="stretch")

reasons = top_denial_reasons(f)
st.plotly_chart(px.bar(reasons, x="denials", y="denial_reason", orientation="h",
                       hover_data=["description", "billed_at_risk"], title="Top denial reasons (CARC)")
                .update_yaxes(autorange="reversed"), width="stretch")
st.dataframe(reasons, width="stretch", hide_index=True)

st.subheader("Outreach queue")
queue = outreach_queue(f)
st.write(f"{len(queue):,} denied claims, sorted by billed amount.")
st.download_button("Download CSV", queue.to_csv(index=False).encode("utf-8"), "outreach_queue.csv", "text/csv")
