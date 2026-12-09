"""Browser UI: enter an NSE ticker and see its sealed snapshot."""

import pandas as pd
import streamlit as st

from equity_research.providers import ProviderError, YFinanceProvider

st.set_page_config(page_title="Equity Research Engine", layout="wide")
st.title("Equity Research Engine")
st.caption(
    "Educational only. Figures come from yfinance and are not filing-verified. Not investment advice; "
    "consult a SEBI-registered investment adviser."
)

ticker = st.text_input("NSE ticker", value="RELIANCE.NS", help="Add the .NS suffix, e.g. TCS.NS")

if st.button("Fetch snapshot") and ticker.strip():
    try:
        snap = YFinanceProvider().fetch(ticker.strip().upper())
    except ProviderError as exc:
        st.error(str(exc))
    else:
        st.subheader(f"{snap.ticker} · as of {snap.as_of.isoformat()}")
        rows = [
            {"field": name, "value": "not provided" if value is None else value}
            for name, value in snap.fields.items()
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption(f"Source: {snap.source} · SHA-256: {snap.sha256}")
