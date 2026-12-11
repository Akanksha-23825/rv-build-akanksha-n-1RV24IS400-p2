import streamlit as st

from reconcile import reconcile


st.set_page_config(page_title="Rider COD reconciliation", layout="wide")
st.title("Rider COD reconciliation")

totals, mismatches, unverified = reconcile()

st.subheader("Per-rider totals")
st.dataframe(totals, use_container_width=True, hide_index=True)

st.subheader("Mismatches and pending shipments")
st.dataframe(mismatches, use_container_width=True, hide_index=True)

st.subheader("Unverified collections")
st.dataframe(unverified, use_container_width=True, hide_index=True)
