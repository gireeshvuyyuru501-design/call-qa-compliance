import asyncio
from datetime import date

import plotly.graph_objects as go
import streamlit as st

from workflow import main

st.title("DataAnalyzer")
st.caption("Synthetic transaction disputes by merchant")
selected = st.date_input("Reporting month", value=date(2026, 11, 1))

if st.button("Analyze disputes", type="primary"):
    try:
        report = asyncio.run(main(selected.strftime("%Y-%m"), display=False))
    except Exception as error:
        st.error(f"Analysis failed: {error}")
        st.stop()

    rows = report["rows"]
    if rows:
        top = rows[0]
        st.write(f"Top result: {top['merchant']} ({top['disputed_transactions']} disputes)")
        chart = go.Figure(go.Bar(
            x=[row["merchant"] for row in rows],
            y=[row["disputed_transactions"] for row in rows],
        ))
        chart.update_layout(xaxis_title="Merchant", yaxis_title="Disputes")
        st.plotly_chart(chart)
    else:
        st.info("No disputed transactions in this month.")

    st.write("Source:", report["source"])
    st.write("Columns:", ", ".join(report["source_columns"]))
    st.write("Date parameters:", report["parameters"])
    st.code(report["sql"], language="sql")
