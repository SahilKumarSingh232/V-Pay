import base64
from html import escape
from typing import Any

import streamlit as st

from ..database import get_transactions, is_admin
from ..formatting import Indian_money, make_qr
from ..state import open_qr_scanner, set_page


def render_sidebar(user: dict[str, Any]) -> None:
    with st.sidebar:
        st.markdown("### :material/account_balance_wallet: VirtualPay")
        st.caption(f"{user['name']} · +91 {user['phone']}")
        st.divider()
        current = st.session_state.get("nav_page", "Overview")
        for label, icon in (
            ("Overview", ":material/dashboard:"),
            ("My accounts", ":material/account_balance:"),
            ("Transfer money", ":material/swap_horiz:"),
            ("History", ":material/history:"),
        ):
            st.button(label, icon=icon, width="stretch", type="primary" if current == label else "secondary",
                      on_click=set_page, args=(label,), key=f"nav_{label}")
        st.divider()
        if st.button("Sign out", icon=":material/logout:", width="stretch"):
            st.session_state.auth_stage = "phone"
            st.session_state.pop("user_phone", None)
            st.session_state.camera_enabled = False
            st.rerun()


def render_overview(user: dict[str, Any], accounts: list[dict[str, Any]]) -> None:
    first_name = escape(user["name"].split()[0])
    st.markdown(
        f'<div class="vp-welcome"><div><div class="vp-kicker">YOUR MONEY, IN GOOD COMPANY</div>'
        f'<h1>Good to see you, {first_name}</h1><div style="color:#60736b">A little clarity goes a long way.</div></div></div>',
        unsafe_allow_html=True,
    )
    hide_balance = st.toggle("Hide balances", key="hide_balances", help="Mask balance amounts on this screen")

    total_allocated = sum(item["balance"] for item in accounts)
    available_value = "Unlimited" if is_admin(user["phone"]) else Indian_money(user["bank_balance"] - total_allocated)
    balance_value = "Unlimited" if is_admin(user["phone"]) else Indian_money(user["bank_balance"])
    if hide_balance:
        available_value = balance_value = "••••••"

    hero_col, qr_col = st.columns([1.25, 1], gap="large", vertical_alignment="center")
    with hero_col:
        st.markdown(
            f'<section class="vp-hero"><div><div class="vp-hero-title">TOTAL BALANCE &nbsp;·&nbsp; {escape(user["bank"])} &nbsp;····&nbsp; {escape(user["last4"])}</div>'
            f'<div class="vp-hero-value">{balance_value}</div><div class="vp-hero-note">Everything in one place, with room for every goal.</div></div>'
            '<div class="vp-hero-foot"><span class="vp-live-dot"></span> Your demo account is ready</div></section>',
            unsafe_allow_html=True,
        )
        metrics = st.columns(2, gap="medium")
        metrics[0].metric("Set aside for goals", "••••••" if hide_balance else Indian_money(total_allocated), delta=f"{len(accounts)} active goals")
        metrics[1].metric("Available to allocate", available_value, delta="Ready when you are")
    with qr_col, st.container(border=True):
        st.markdown('<div class="vp-kicker">YOUR PAYMENT ID</div>', unsafe_allow_html=True)
        qr_data = base64.b64encode(make_qr("virtualpay://receive/" + user["virtual_id"])).decode("ascii")
        st.markdown(f'<div style="text-align:center"><img src="data:image/png;base64,{qr_data}" alt="QR code for your VirtualPay ID" width="150" height="150" style="border-radius:14px;background:white;padding:8px"></div>', unsafe_allow_html=True)
        st.markdown(f"<div style='text-align:center;font-weight:800;font-size:1.05rem;color:#193d30'>{escape(user['virtual_id'])}</div>", unsafe_allow_html=True)
        st.caption("Share your code to receive demo transfers.")
        st.button("Scan a QR code", icon=":material/qr_code_scanner:", on_click=open_qr_scanner, width="stretch")

    st.markdown('<div class="vp-section-head"><div><div class="vp-section-label">MAKE A MOVE</div><h3 style="margin:0">Quick actions</h3></div></div>', unsafe_allow_html=True)
    action_cols = st.columns(3, gap="medium")
    action_cols[0].button("Transfer money", icon=":material/swap_horiz:", type="primary", width="stretch", on_click=set_page, args=("Transfer money",))
    action_cols[1].button("Manage accounts", icon=":material/account_balance_wallet:", width="stretch", on_click=set_page, args=("My accounts",))
    action_cols[2].button("Explore activity", icon=":material/history:", width="stretch", on_click=set_page, args=("History",))

    st.markdown('<div class="vp-section-head"><div><div class="vp-section-label">YOUR MONEY WITH PURPOSE</div><h3 style="margin:0">Savings goals</h3></div></div>', unsafe_allow_html=True)
    st.caption("A snapshot of the budgets you’re building, all from one balance.")
    if accounts:
        palette = [("#e8f4ec", "#2d8058", "#d9eddf"), ("#eff0fa", "#5b63a5", "#e3e4f5"),
                   ("#fcf2df", "#a86e19", "#f7ead0"), ("#e8f3f4", "#317982", "#d8ecee")]
        goal_cols = st.columns(2, gap="medium")
        for index, account in enumerate(accounts):
            tint, color, glow = palette[index % len(palette)]
            amount = max(int(account["balance"]), 0)
            budget = max(int(account["budget"]), 1)
            ratio = min(1, amount / budget)
            pct = round(ratio * 100)
            icon = escape(str(account["emoji"]))
            name = escape(str(account["name"]))
            desc = escape(str(account["description"]))
            shown_amount = "••••••" if hide_balance else Indian_money(amount)
            with goal_cols[index % 2]:
                st.markdown(
                    f'<div class="vp-goal-card" style="--goal-tint:{tint};--goal-color:{color};--goal-glow:{glow}">'
                    f'<div class="vp-goal-top"><div class="vp-goal-icon">{icon}</div><div class="vp-goal-amount">{shown_amount}</div></div>'
                    f'<div class="vp-goal-name">{name}</div><div class="vp-goal-desc">{desc}</div>'
                    f'<div class="vp-goal-progress"><span style="width:{pct}%"></span></div>'
                    f'<div class="vp-goal-meta"><span>{pct}% funded</span><span>Goal {"hidden" if hide_balance else Indian_money(budget)}</span></div></div>',
                    unsafe_allow_html=True,
                )
        st.button("Open your accounts", icon=":material/arrow_forward:", on_click=set_page, args=("My accounts",))
    else:
        with st.container(border=True):
            st.markdown("#### Start with a goal of your own")
            st.caption("Travel, a new laptop, or a rainy day fund. Give your next goal a name and a place to grow.")
            st.button("Create your first goal", icon=":material/add:", type="primary", on_click=set_page, args=("My accounts",))

    st.markdown('<div class="vp-section-head"><div><div class="vp-section-label">THE LATEST</div><h3 style="margin:0">Recent activity</h3></div></div>', unsafe_allow_html=True)
    activity = get_transactions(user["phone"])
    if activity.empty:
        st.markdown('<div class="vp-empty-state"><div class="vp-empty-mark">↗</div><div class="vp-option-title">Your story starts with one move</div><div class="vp-option-copy">A transfer or a new savings goal will appear here, so you can always see where your money went.</div></div>', unsafe_allow_html=True)
        empty_actions = st.columns(2)
        empty_actions[0].button("Create a savings goal", icon=":material/add:", on_click=set_page, args=("My accounts",))
        empty_actions[1].button("Make a transfer", icon=":material/swap_horiz:", type="primary", on_click=set_page, args=("Transfer money",))
    else:
        for _, item in activity.head(4).iterrows():
            title = escape(str(item["Transaction"]))
            detail = escape(str(item["Details"]))
            account_name = escape(str(item["Virtual account"]))
            date = escape(str(item["Date"]))
            raw_amount = str(item["Amount"])
            amount = "••••••" if hide_balance else (escape(raw_amount) if raw_amount.startswith("−") else "+" + escape(raw_amount))
            st.markdown(
                f'<div class="vp-activity-row"><div class="vp-activity-mark">↗</div>'
                f'<div><div class="vp-activity-title">{title}</div><div class="vp-activity-detail">{detail} · {account_name} · {date}</div></div>'
                f'<div class="vp-activity-amount">{amount}</div></div>', unsafe_allow_html=True)
        st.button("View full activity", icon=":material/arrow_forward:", on_click=set_page, args=("History",))
