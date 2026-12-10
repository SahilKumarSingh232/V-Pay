"""VirtualPay Streamlit entry point. Run with `streamlit run app.py`."""

import streamlit as st

from virtualpay.database import (
    ensure_admin_profile,
    get_user,
    initialize_database,
    list_accounts,
    repair_legacy_internal_transfers,
)
from virtualpay.state import render_flash, set_page
from virtualpay.ui.accounts import render_accounts
from virtualpay.ui.auth import render_login
from virtualpay.ui.history import render_activity
from virtualpay.ui.home import render_overview, render_sidebar
from virtualpay.ui.transfer import render_transfer
from virtualpay.ui.focus import focus_first_field

st.set_page_config(page_title="VirtualPay", page_icon=":material/account_balance_wallet:", layout="wide")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root { --vp-ink:#162b24; --vp-muted:#60736b; --vp-green:#155b43; --vp-soft:#e8f2ec; --vp-line:#dce7df; --vp-paper:#f3f5f0; --vp-gold:#efc879; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:radial-gradient(ellipse at 83% 3%,rgba(205,229,213,.65) 0,transparent 33rem),radial-gradient(ellipse at 0% 80%,rgba(238,231,208,.45) 0,transparent 30rem),var(--vp-paper); color:var(--vp-ink); }
    .block-container { max-width:1320px; padding:2.1rem 3rem 4rem; }
    h1,h2,h3 { font-family:'Manrope','DM Sans',sans-serif; letter-spacing:-.035em; color:var(--vp-ink); }
    h1 { font-size:2.25rem !important; font-weight:800 !important; }
    [data-testid="stCaptionContainer"] { color:var(--vp-muted); }
    [data-testid="stVerticalBlockBorderWrapper"] { border-color:rgba(205,220,210,.82); border-radius:22px; background:rgba(255,255,255,.88); box-shadow:0 12px 32px rgba(28,60,45,.055); }
    [data-testid="stMetric"] { background:rgba(255,255,255,.78); border:1px solid rgba(205,220,210,.9); border-radius:17px; padding:15px 18px; }
    [data-testid="stMetricLabel"] { color:var(--vp-muted); font-size:.83rem; }
    [data-testid="stMetricValue"] { font-family:'Manrope',sans-serif; color:var(--vp-ink); font-weight:800; }
    [data-testid="stMetricValue"] div { font-size:clamp(1.25rem,2.2vw,2rem); }
    .stButton > button { min-height:48px; border-radius:14px; border:1px solid var(--vp-line); font-weight:700; transition:transform .2s ease, box-shadow .2s ease, background .2s ease; }
    .stButton > button:hover { transform:translateY(-2px); box-shadow:0 10px 24px rgba(20,91,67,.14); border-color:#a7c7b4; }
    .stButton > button:focus-visible, input:focus-visible { outline:3px solid #7ab796 !important; outline-offset:2px; }
    .stButton > button[kind="primary"] { background:var(--vp-green); border-color:var(--vp-green); }
    [data-testid="stSidebar"] { background:linear-gradient(180deg,#eaf3ed,#f3f5f0); border-right:1px solid var(--vp-line); }
    [data-testid="stSidebar"] button { text-align:left; }
    [data-testid="stTextInput"] input, [data-testid="stNumberInput"] input { min-height:44px; border-radius:11px; }
    .vp-kicker { color:#4f7662; font-size:.74rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; margin-bottom:.45rem; }
    .vp-hero { position:relative; isolation:isolate; overflow:hidden; min-height:238px; display:flex; flex-direction:column; justify-content:space-between; background:linear-gradient(118deg,#103f32 0%,#155d43 54%,#27815b 100%); border-radius:28px; padding:30px 34px; color:white; margin:.2rem 0 1.1rem; box-shadow:0 22px 44px rgba(20,75,54,.22); animation:vp-rise .55s ease both; }
    .vp-hero:before,.vp-hero:after { content:''; position:absolute; z-index:-1; border:1px solid rgba(255,255,255,.14); border-radius:50%; }
    .vp-hero:before { width:330px;height:330px;right:-60px;top:-180px;box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025); }
    .vp-hero:after { width:170px;height:170px;right:160px;bottom:-130px;background:rgba(239,200,121,.10); }
    .vp-hero * { color:white !important; }
    .vp-hero-title { font-family:'Manrope',sans-serif; font-size:.92rem; opacity:.85; }
    .vp-hero-value { font-family:'Manrope',sans-serif; font-size:clamp(2.5rem,4.8vw,3.8rem); font-weight:800; letter-spacing:-.055em; line-height:1.12; margin:.5rem 0 .4rem; }
    .vp-hero-note { font-size:.9rem; opacity:.82; }
    .vp-hero-foot { display:flex; gap:9px; align-items:center; margin-top:22px; font-size:.8rem; color:#eff8f1; }
    .vp-live-dot { width:8px;height:8px;border-radius:50%;background:#a5e2b7;box-shadow:0 0 0 4px rgba(165,226,183,.15); }
    .vp-welcome { display:flex; align-items:flex-end; justify-content:space-between; gap:20px; margin-bottom:1.35rem; }
    .vp-welcome h1 { margin-bottom:.15rem; }
    .vp-section-head { display:flex; align-items:end; justify-content:space-between; gap:12px; margin:1.6rem 0 .55rem; }
    .vp-section-label { font-size:.73rem; font-weight:800; color:#648073; letter-spacing:.14em; text-transform:uppercase; margin:.25rem 0 .15rem; }
    .vp-goal-card { min-height:165px; position:relative; overflow:hidden; border-radius:21px; padding:20px 21px 16px; border:1px solid rgba(205,220,210,.8); background:linear-gradient(145deg,#fff,#f7faf7); box-shadow:0 10px 28px rgba(28,60,45,.05); transition:transform .2s ease,box-shadow .2s ease; animation:vp-rise .45s ease both; }
    .vp-goal-card:hover { transform:translateY(-3px);box-shadow:0 16px 34px rgba(28,60,45,.10); }
    .vp-goal-card:after { content:'';position:absolute;width:110px;height:110px;border-radius:50%;right:-50px;top:-55px;background:var(--goal-glow,#e3f1e7);opacity:.75; }
    .vp-goal-top { display:flex;align-items:center;justify-content:space-between;gap:10px;position:relative;z-index:1; }
    .vp-goal-icon { display:grid;place-items:center;width:42px;height:42px;border-radius:14px;background:var(--goal-tint,#e8f2ec);font-size:1.25rem; }
    .vp-goal-amount { font-family:'Manrope',sans-serif;font-size:1.12rem;font-weight:800;color:#193d30; }
    .vp-goal-name { font-family:'Manrope',sans-serif;font-weight:800;font-size:1.05rem;color:#19342a;margin-top:12px;position:relative;z-index:1; }
    .vp-goal-desc { font-size:.82rem;color:#698078;margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;position:relative;z-index:1; }
    .vp-goal-progress { height:7px;background:#e8eee9;border-radius:99px;margin-top:16px;overflow:hidden; }
    .vp-goal-progress span { display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--goal-color,#1d7752),#75ba87);animation:vp-fill .8s ease both; }
    .vp-goal-meta { display:flex;justify-content:space-between;font-size:.72rem;color:#71837b;margin-top:7px; }
    [class*="st-key-overview_goal_"] button { position:relative;isolation:isolate;overflow:hidden;display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;min-height:175px;height:175px;padding:20px 21px;border-radius:21px;text-align:left!important;white-space:normal;background:linear-gradient(145deg,#fff,#f7faf7)!important;border:1px solid rgba(205,220,210,.9)!important;box-shadow:0 10px 28px rgba(28,60,45,.06);transition:transform .2s ease,box-shadow .2s ease; }
    [class*="st-key-overview_goal_"] button:before { content:'';position:absolute;z-index:-1;width:120px;height:120px;right:-55px;top:-58px;border-radius:50%;background:linear-gradient(145deg,#e5f3e9,#d7ecde);opacity:.9; }
    [class*="st-key-overview_goal_"] button:hover { transform:translateY(-3px);box-shadow:0 16px 34px rgba(28,60,45,.12);border-color:#afd0b9!important; }
    [class*="st-key-overview_goal_"] button:focus-visible { outline:3px solid #7ab796!important;outline-offset:3px; }
    [class*="st-key-overview_goal_"] button [data-testid="stMarkdownContainer"] { display:flex!important;flex-direction:column!important;align-items:flex-start!important;justify-content:flex-start!important;width:100%;text-align:left!important; }
    [class*="st-key-overview_goal_"] button p { display:block!important;position:static!important;width:auto!important;margin:0!important;text-align:left!important; }
    [class*="st-key-overview_goal_"] button p:first-child { display:grid!important;place-items:center;width:42px!important;height:42px;padding:0;border-radius:14px;background:#e8f4ec;font-size:1.25rem;margin-bottom:12px!important; }
    [class*="st-key-overview_goal_"] button p:nth-child(2) { color:#19342a;font-family:'Manrope',sans-serif;font-size:1.08rem;font-weight:800;margin-bottom:3px!important; }
    [class*="st-key-overview_goal_"] button p:nth-child(3) { color:#698078;font-size:.84rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis; }
    [class*="st-key-overview_goal_"] button p:nth-child(4) { position:absolute!important;top:23px!important;right:21px!important;color:#62806e;font-size:.7rem;font-weight:800;letter-spacing:.1em; }
    .vp-activity-row { display:grid;grid-template-columns:42px 1fr auto;align-items:center;gap:13px;padding:13px 0;border-bottom:1px solid #edf1ed; }
    .vp-activity-row:last-child { border-bottom:0; }
    .vp-activity-mark { width:40px;height:40px;border-radius:13px;display:grid;place-items:center;background:#eef5ef;color:#246549;font-size:1.05rem; }
    .vp-activity-title { font-weight:750;color:#1d332a;font-size:.9rem; }
    .vp-activity-detail { color:#718179;font-size:.77rem;margin-top:2px; }
    .vp-activity-amount { font-family:'Manrope',sans-serif;font-weight:800;color:#214b37;white-space:nowrap; }
    .vp-option-card { min-height:175px;padding:21px;border:1px solid #dce7df;border-radius:21px;background:linear-gradient(145deg,#fff,#f5faf6);box-shadow:0 10px 26px rgba(28,60,45,.05);transition:transform .2s ease,box-shadow .2s ease; }
    .vp-option-card:hover { transform:translateY(-3px);box-shadow:0 16px 34px rgba(28,60,45,.1); }
    .st-key-account-option-main, .st-key-account-option-virtual, .st-key-account-option-create { position:relative; }
    .st-key-account-option-main [data-testid="stElementContainer"]:has([data-testid="stButton"]), .st-key-account-option-virtual [data-testid="stElementContainer"]:has([data-testid="stButton"]), .st-key-account-option-create [data-testid="stElementContainer"]:has([data-testid="stButton"]) { position:absolute;inset:0;z-index:3; }
    .st-key-account-option-main .stButton > button, .st-key-account-option-virtual .stButton > button, .st-key-account-option-create .stButton > button { position:absolute;inset:0;width:100%;height:100%;min-height:0;padding:0;background:transparent!important;border:0!important;color:transparent!important;box-shadow:none!important;transform:none!important; }
    .st-key-account-option-main .stButton > button:focus-visible, .st-key-account-option-virtual .stButton > button:focus-visible, .st-key-account-option-create .stButton > button:focus-visible { outline:3px solid #7ab796!important;outline-offset:3px; }
    .st-key-account-option-main:has(.stButton button:hover) .vp-option-card, .st-key-account-option-virtual:has(.stButton button:hover) .vp-option-card, .st-key-account-option-create:has(.stButton button:hover) .vp-option-card { transform:translateY(-3px);box-shadow:0 16px 34px rgba(28,60,45,.1); }
    .vp-option-icon { display:grid;place-items:center;width:46px;height:46px;border-radius:15px;background:#e8f2ec;color:#155b43;font-size:1.25rem;margin-bottom:14px; }
    .vp-option-title { font-family:'Manrope',sans-serif;font-weight:800;font-size:1.06rem;color:#19342a; }
    .vp-option-copy { font-size:.84rem;color:#6a7c73;margin-top:5px;line-height:1.5; }
    .vp-transfer-banner { padding:25px 28px;border-radius:24px;background:linear-gradient(112deg,#123f32,#1b6e4d 72%,#288260);color:white;box-shadow:0 18px 36px rgba(20,75,54,.16);margin:.4rem 0 1rem; }
    .vp-transfer-banner h2 { color:white !important;margin:0;font-family:'Manrope',sans-serif;letter-spacing:-.04em; }
    .vp-transfer-banner p { color:rgba(255,255,255,.83);margin:.35rem 0 0; }
    .vp-empty-state { text-align:center;padding:30px 22px;border-radius:22px;background:linear-gradient(145deg,#fff,#f2f8f3);border:1px solid var(--vp-line); }
    .vp-empty-mark { display:grid;place-items:center;width:56px;height:56px;border-radius:18px;margin:0 auto 12px;background:#e4f1e8;color:#155b43;font-size:1.4rem;font-weight:800; }
    @keyframes vp-rise { from { opacity:0;transform:translateY(8px); } to { opacity:1;transform:translateY(0); } }
    @keyframes vp-fill { from { width:0; } }
    @media (max-width:1100px) { div[data-testid="stHorizontalBlock"]:has(.vp-hero) { flex-direction:column; } div[data-testid="stHorizontalBlock"]:has(.vp-hero) > div[data-testid="column"] { width:100% !important; min-width:100% !important; flex:1 1 100% !important; } }
    @media (max-width:850px) { .block-container { padding:1.5rem 1.4rem 3rem; } }
    @media (max-width:700px) { .block-container { padding:1.1rem 1rem 2rem; } h1 { font-size:1.8rem !important; } .vp-hero { min-height:210px;padding:23px; } .vp-welcome { align-items:flex-start;flex-direction:column;gap:4px; } }
    @media (prefers-reduced-motion:reduce) { *,*::before,*::after { scroll-behavior:auto !important;transition:none !important;animation:none !important; } }
    </style>
    """,
    unsafe_allow_html=True,
)
initialize_database()
ensure_admin_profile()
repair_legacy_internal_transfers()

if "auth_stage" not in st.session_state:
    st.session_state.auth_stage = "phone"

if st.session_state.auth_stage != "signed_in":
    render_login()
    focus_first_field(f"auth:{st.session_state.auth_stage}")
else:
    user = get_user(st.session_state.user_phone)
    if user is None:
        st.session_state.auth_stage = "phone"
        st.rerun()
    accounts = list_accounts(user["phone"])
    render_sidebar(user)
    page = st.session_state.get("nav_page", "Overview")
    if page != "Overview":
        st.button("Home", icon=":material/arrow_back:", on_click=set_page, args=("Overview",))
    if page != "Transfer money":
        st.session_state.camera_enabled = False
    render_flash()
    if page == "Overview":
        render_overview(user, accounts)
        focus_first_field("overview")
    elif page == "My accounts":
        render_accounts(user, accounts)
        account_view = st.session_state.get("account_page_view", "menu")
        account_action = st.session_state.get("account_action", "overview")
        account_id = st.session_state.get("selected_account_id", "")
        focus_first_field(f"accounts:{account_view}:{account_id}:{account_action}")
    elif page == "Transfer money":
        render_transfer(user, accounts)
        focus_first_field("transfer")
    elif page == "History":
        render_activity(user["phone"], accounts)
        focus_first_field("history")
