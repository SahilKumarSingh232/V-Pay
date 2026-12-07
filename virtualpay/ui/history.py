from typing import Any

import streamlit as st

from ..database import get_transactions
from ..formatting import Indian_money
from ..state import set_page

def show_transaction_table(phone: str, limit: int | None = None) -> None:
    frame = get_transactions(phone)
    if frame.empty:
        st.info("No transactions yet.")
        return
    if limit:
        frame = frame.head(limit)
    visible = frame[["Transaction", "Details", "Virtual account", "Date", "Amount", "Status"]]
    st.dataframe(visible, hide_index=True, alt="VirtualPay transaction history")


def render_activity(phone: str, accounts: list[dict[str, Any]]) -> None:
    st.markdown('<div class="vp-kicker">YOUR MONEY, ACCOUNTED FOR</div>', unsafe_allow_html=True)
    st.title("Activity")
    st.caption("Every payment and allocation, all in one place.")
    frame = get_transactions(phone)
    if frame.empty:
        st.markdown('<div class="vp-empty-state"><div class="vp-empty-mark">↗</div><div class="vp-option-title">Your activity is ready to grow</div><div class="vp-option-copy">Transfers, payments, and budget changes will be collected here in one clear timeline.</div></div>', unsafe_allow_html=True)
        actions = st.columns(2)
        actions[0].button("Create a savings goal", icon=":material/add:", on_click=set_page, args=("My accounts",))
        actions[1].button("Make a transfer", icon=":material/swap_horiz:", type="primary", on_click=set_page, args=("Transfer money",))
        return
    incoming = int(frame["amount"].clip(lower=0).sum())
    outgoing = abs(int(frame["amount"].clip(upper=0).sum()))
    metrics = st.columns(3, gap="medium")
    metrics[0].metric("Total activity", len(frame), delta="Recorded transactions")
    metrics[1].metric("Money received", Indian_money(incoming))
    metrics[2].metric("Money sent", Indian_money(outgoing))
    st.markdown('<div class="vp-section-head"><div><div class="vp-section-label">FIND A TRANSACTION</div><h3 style="margin:0">Your activity</h3></div></div>', unsafe_allow_html=True)
    filters = st.columns([2, 1], vertical_alignment="bottom")
    with filters[0]:
        query = st.text_input("Search transactions", placeholder="Search by name, detail, or account")
    with filters[1]:
        account_filter = st.selectbox("Account", ["All accounts", "Main account"] + [a["name"] for a in accounts])
    if account_filter != "All accounts":
        frame = frame[frame["Virtual account"] == account_filter]
    if query.strip():
        searchable = frame[["Transaction", "Details", "Virtual account"]].astype(str).agg(" ".join, axis=1)
        frame = frame[searchable.str.contains(query.strip(), case=False, na=False)]
    visible = frame[["Transaction", "Details", "Virtual account", "Date", "Amount", "Status"]]
    if visible.empty:
        st.info("No transactions match those filters. Try a different search or account.")
    else:
        st.dataframe(visible, hide_index=True, use_container_width=True, alt="Filtered VirtualPay transaction history")
