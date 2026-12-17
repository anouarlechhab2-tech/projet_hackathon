from __future__ import annotations

import base64
import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.csv_loader import load_sales_csv
from src.explanation import explain
from src.parser import analyze
from src.schemas import Decision
from src.simulation import simulate

st.set_page_config(page_title="Decision Lab · Atelier Rivage", page_icon="◈", layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{--navy:#0c1b3d;--ink:#172644;--muted:#607392;--blue:#0864df;--cyan:#61e5f4;--line:#dce6f4;--paper:#f4f7fc;--green:#008768}
.stApp{background:var(--paper);color:var(--ink);font-family:'DM Sans',sans-serif}.block-container{max-width:1550px;padding-top:1.75rem;padding-bottom:3rem}
h1,h2,h3{font-family:'Manrope',sans-serif;letter-spacing:-.035em;color:var(--ink)}h1{font-size:2.55rem!important}h2{font-size:1.6rem!important}
section[data-testid="stSidebar"]{position:fixed!important;inset:0 auto 0 0!important;align-self:flex-start;height:100vh!important;min-height:100vh!important;flex:0 0 18rem!important;width:18rem!important;min-width:18rem!important;max-width:18rem!important;transform:translateX(0)!important;visibility:visible!important;overflow:visible;background:#0b1838;border-right:1px solid #1e345c;z-index:10}section[data-testid="stSidebar"] [data-testid="stSidebarContent"]{height:100%;max-height:100vh;overflow-y:auto;padding-bottom:170px}section[data-testid="stSidebar"] *{color:#d0daec}section[data-testid="stSidebar"] [data-testid="stRadio"]{display:none}section[data-testid="stSidebar"] [data-testid="stButton"]{margin:2px 0}section[data-testid="stSidebar"] [data-testid="stButton"] button{width:100%;height:46px;justify-content:flex-start;text-align:left;background:transparent;border:1px solid transparent;color:#b8c6dc;padding:0 13px;font-size:.97rem;font-weight:600}section[data-testid="stSidebar"] [data-testid="stButton"] button:hover{background:#152b51;border-color:#264c7f;color:#fff}section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]{background:#193965;border-color:#275995;color:#fff;box-shadow:none}section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]:after{content:'›';margin-left:auto;color:#61e5f4;font-size:1.45rem;font-weight:400}section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] [data-testid="stIconMaterial"]{color:#61e5f4!important}
.brand{display:flex;align-items:center;gap:12px;padding:5px 2px 0}.brand-text{font-family:Manrope,sans-serif;font-size:1.02rem;letter-spacing:.08em;font-weight:800;color:#fff}.brand-mark{display:inline-flex;width:54px;height:54px;border-radius:13px;background:#0864df;color:#fff;align-items:center;justify-content:center;flex:none}.brand-sub{font-size:.86rem;color:#a8bad4;padding:0 0 24px 67px;margin-top:-3px}.side-label{color:#93a9ca;font-size:.73rem;letter-spacing:.15em;font-weight:700;margin:18px 0 6px}.store-footer{position:absolute;bottom:18px;left:18px;width:calc(100% - 36px);z-index:5}.store-card{background:#132849;border:1px solid #263d60;border-radius:14px;padding:13px 14px;display:flex;align-items:center;gap:13px;color:#fff}.store-icon{width:48px;height:48px;border-radius:11px;background:#1b3c63;color:#62e1f3;display:flex;align-items:center;justify-content:center;flex:none}.store-name{font-weight:700;color:#fff;font-size:1rem}.store-kind{color:#aabbd4;font-size:.85rem;margin-top:3px}.demo-status{font-size:.82rem;color:#aabbd4;margin:13px 14px 0}.demo-status i{color:#54ded2;font-style:normal;margin-right:8px}
.topbar{height:56px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #e1e8f2;background:#fff;margin:0 -1rem 24px;padding:0 2rem;color:#5e7190}.crumb{font-size:.96rem}.crumb b{color:#172644}.period{border:1px solid #dce6f4;border-radius:10px;padding:9px 13px;background:#f4f7fc;font-weight:600;color:#53698a}
.wizard-progress{background:#fff;border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin:17px 0 24px;box-shadow:0 4px 14px #102a5208}.wizard-steps{display:flex;align-items:center;justify-content:space-between;gap:8px}.wizard-step{display:flex;align-items:center;gap:10px;flex:1;min-width:0;color:#586e8f;font-weight:650;white-space:nowrap}.wizard-step:not(:last-child):after{content:'';height:1px;background:#cfe0fc;flex:1;margin-left:4px}.wizard-step.done,.wizard-step.current{color:#152744}.wizard-step.current{padding:10px 12px;border-radius:10px;background:#edf4ff;color:#0864df}.wizard-number{display:inline-flex;align-items:center;justify-content:center;flex:none;width:38px;height:38px;border-radius:50%;background:#eef2f7;color:#62738c;font-weight:700}.wizard-step.done .wizard-number{background:#e8f1ff;color:#0864df}.wizard-step.current .wizard-number{background:#0864df;color:#fff}.wizard-mobile{display:none;color:#0864df;font-weight:700}.wizard-mobile span{color:#607392;font-weight:500;margin-left:8px}
.st-key-dashboard_hero{background:radial-gradient(ellipse at 88% 40%,#164e83 0,#102950 31%,transparent 62%),linear-gradient(112deg,#0b1838,#10264c);color:white;padding:34px 36px 30px;border-radius:20px;margin-bottom:23px;min-height:238px;position:relative;overflow:hidden;box-shadow:0 12px 30px #10283f18}.st-key-dashboard_hero:after{content:'';position:absolute;right:-30px;top:12px;width:48%;height:110%;opacity:.2;pointer-events:none;background-image:linear-gradient(#69e3ff44 1px,transparent 1px),linear-gradient(90deg,#69e3ff44 1px,transparent 1px);background-size:46px 46px;transform:skewY(-7deg)}.st-key-dashboard_hero h1{color:#fff;font-size:2.8rem!important;margin:12px 0}.st-key-dashboard_hero p{color:#c6d5ec;font-size:1.04rem;max-width:680px}.st-key-dashboard_hero [data-testid="stButton"]{position:relative;z-index:1}.st-key-dashboard_hero [data-testid="stButton"] button{background:#0864df;border-color:#0864df;color:#fff}.eyebrow{color:#64e4f3;font-weight:800;letter-spacing:.16em;font-size:.78rem;text-transform:uppercase}
.card{background:white;border:1px solid var(--line);border-radius:18px;padding:24px;box-shadow:0 4px 14px #102a5208}.card h3{margin:0 0 5px}.muted{color:var(--muted)}.mini-label{font-size:.77rem;letter-spacing:.13em;color:var(--blue);font-weight:800;text-transform:uppercase}.stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,230px),1fr));gap:18px}.stat{background:white;border:1px solid var(--line);border-radius:16px;padding:20px 22px;box-shadow:0 4px 14px #102a5208;min-height:142px;min-width:0}.stat-label{color:var(--muted);font-weight:600}.stat-value{font:800 2rem Manrope,sans-serif;margin:12px 0 8px;color:var(--ink);white-space:nowrap}.badge{display:inline-block;background:#e7f7f1;color:#008467;border-radius:8px;padding:5px 10px;font-weight:700;font-size:.86rem}.badge-red{background:#fff0f0;color:#ba3a3a}.upload{background:#f7faff;border:1.5px dashed #91baff;border-radius:16px;padding:42px;text-align:center}.stepbar{background:white;border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin:17px 0 24px}.stepactive{background:#edf4ff!important;color:#075fda!important;border-color:#cfe0fc!important}.callout{background:#eef5ff;padding:15px 18px;border-radius:12px;color:#425879;margin-top:12px}.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700;min-height:2.75rem}.stButton>button[kind="primary"],.stFormSubmitButton>button[kind="primary"]{background:#0864df;border-color:#0864df}.stProgress>div>div{background:#0864df}.stAlert{border-radius:12px}.stDataFrame{border-radius:12px;overflow:hidden}
.st-key-dashboard_sales,.st-key-dashboard_history,.st-key-import_drop,.st-key-import_preview,.st-key-decision_form,.st-key-assumptions_form,.st-key-results_distribution,.st-key-results_sensitivity{background:#fff;border:1px solid var(--line);border-radius:17px;padding:21px;box-shadow:0 4px 14px #102a5208}
.st-key-assumptions_form [data-testid="stForm"]{background:transparent;border:0;padding:0}
@media(max-width:850px){.st-key-dashboard_hero{padding:26px 24px;min-height:210px}.st-key-dashboard_hero h1{font-size:2.1rem!important}.stats-grid{grid-template-columns:1fr;gap:12px}.stat{min-height:unset;padding:16px 18px}.stat-value{font-size:1.8rem;margin:8px 0}.block-container{padding-left:1rem;padding-right:1rem}}
@media(max-width:850px){.wizard-progress{padding:12px 15px;margin:12px 0 18px}.wizard-steps{display:none}.wizard-mobile{display:block}.stMainBlockContainer .stHorizontalBlock{flex-wrap:wrap;gap:12px}.stMainBlockContainer .stHorizontalBlock>[data-testid="column"]{flex:1 1 100%!important;width:100%!important;min-width:0!important}.topbar{margin-left:-1rem;margin-right:-1rem;padding:0 1rem}.period{font-size:.82rem;padding:7px 9px}}
[data-testid="stToolbar"]{display:none!important}
/* Sidebar: align the brand, navigation groups and shop footer consistently. */
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"]{height:0!important;min-height:0!important;padding:0!important;margin:0!important;overflow:hidden!important}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"]{box-sizing:border-box!important;padding:10px 14px 18px!important;position:relative!important;height:auto!important;max-height:none!important;overflow:visible!important}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"]>div{gap:0!important}
.brand{gap:11px;padding:0 6px;min-height:48px;margin-top:0!important}
.brand-mark{width:54px;height:54px;border-radius:12px}
.brand-text{font-size:.96rem;letter-spacing:.07em;white-space:nowrap}
.brand-sub{padding:0 0 20px 63px;margin-top:-3px;font-size:.82rem;line-height:1.35;white-space:nowrap}
.side-label{margin:19px 10px 7px;padding-left:2px;font-size:.7rem;line-height:1.4}
section[data-testid="stSidebar"] [data-testid="stButton"]{margin:0 0 4px!important}
section[data-testid="stSidebar"] [data-testid="stButton"] button{height:44px!important;border-radius:10px!important;padding:0 11px!important;font-size:.93rem!important}
.store-footer{left:14px;bottom:14px;width:calc(100% - 28px)}
.store-card{min-height:70px;padding:11px 12px;gap:11px}
.store-icon{width:42px;height:42px}
.store-name{font-size:.94rem}
.store-kind{font-size:.8rem}
.demo-status{margin:10px 11px 0;font-size:.77rem;white-space:nowrap}
/* Stable sidebar layout: top brand, naturally grouped links, bottom shop card. */
section[data-testid="stSidebar"]{position:sticky!important;top:0!important}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"]{position:relative!important;height:100vh!important;max-height:100vh!important;overflow-y:auto!important;padding:10px 14px 155px!important;box-sizing:border-box!important}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"]>div{height:100%;min-height:100vh;display:flex;flex-direction:column;box-sizing:border-box}
.store-footer{position:absolute!important;left:14px!important;right:14px!important;bottom:12px!important;width:auto!important;margin:0!important;padding:0!important;z-index:5}
.brand{position:relative;top:auto;left:auto;right:auto;margin:0!important}
.brand-sub{position:relative;top:auto;left:auto;margin-top:-3px;padding:0 0 20px 63px}
.side-label:first-of-type{margin-top:19px}
.store-footer{position:relative!important;left:auto!important;right:auto!important;bottom:auto!important;width:100%!important;margin:auto 0 0!important;padding-top:24px!important;padding-bottom:0!important;z-index:auto}
@media(max-height:650px){section[data-testid="stSidebar"] [data-testid="stSidebarContent"]{padding-bottom:18px!important}.side-label{margin-top:13px}}
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"]{flex:0 0 0!important;height:0!important;min-height:0!important;max-height:0!important;padding:0!important;margin:0!important;overflow:hidden!important}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"]{display:flex!important;flex-direction:column!important;height:100vh!important;max-height:100vh!important;overflow:hidden!important;padding:18px 16px 16px!important;box-sizing:border-box!important}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{flex:1 1 auto!important;height:auto!important;min-height:0!important;max-height:none!important;display:flex!important;flex-direction:column!important;overflow:hidden!important}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]>div{flex:1 1 auto!important;height:100%!important;min-height:0!important;display:flex!important;flex-direction:column!important}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]{flex:1 1 auto!important;height:100%!important;min-height:0!important;display:flex!important;flex-direction:column!important;justify-content:flex-start!important}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]>div:nth-child(2),section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]>div:last-child{margin-top:auto!important}
.brand-wrap{display:flex;justify-content:center;align-items:center;width:100%;padding:2px 0 0}
.brand-logo{width:min(100%,232px);height:auto;display:block}
.side-label{text-align:center;margin-left:0!important;margin-right:0!important;padding-left:0!important}
section[data-testid="stSidebar"] [data-testid="stButton"] button{justify-content:center!important;text-align:center!important;position:relative!important}
section[data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"]:after{position:absolute!important;right:12px!important;margin-left:0!important}
.store-footer{position:relative!important;left:auto!important;right:auto!important;bottom:auto!important;width:100%!important;margin:0!important;padding:0!important}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]>div:last-child{margin-top:auto!important}
section[data-testid="stSidebar"] .brand-wrap{flex:0 0 auto!important;margin-bottom:20px!important}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]>div:has(.store-footer){margin-top:auto!important;padding-bottom:0!important}
section[data-testid="stSidebar"]{position:sticky!important;top:0!important;inset:auto!important}
section[data-testid="stSidebar"] .store-footer{position:fixed!important;left:16px!important;right:auto!important;bottom:14px!important;width:calc(18rem - 32px)!important;margin:0!important;z-index:20!important}
.store-card{justify-content:center}
.demo-status{text-align:center;margin-left:0;margin-right:0}
</style>""", unsafe_allow_html=True)

PAGES = ["Tableau de bord", "Import CSV", "Nouvelle simulation", "Hypothèses IA", "Résultats"]
STEPS = ["Importer", "Calibrer", "Décrire", "Simuler", "Décider"]
DEMO_PATH = Path(__file__).parent / "data" / "ventes_juin_2025.csv"
_LOGO_SRC = "data:image/png;base64," + base64.b64encode((Path(__file__).parent / "assets" / "decision-lab-logo.png").read_bytes()).decode()

def money(value):
    return f"{value:,.0f} €".replace(",", " ")

def init_state():
    if "sales_df" not in st.session_state:
        st.session_state.sales_df, _ = load_sales_csv(DEMO_PATH)
        st.session_state.source_name = DEMO_PATH.name
    st.session_state.setdefault("page", "Tableau de bord")
    st.session_state.setdefault("wizard_step", 1)
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("active_product", "T-shirt Rivage")

init_state()

def set_page(page_name):
    st.session_state.page = page_name

with st.sidebar:
    st.markdown(f'<div class="brand-wrap"><img class="brand-logo" src="{_LOGO_SRC}" alt="Decision Lab — Testez avant de décider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="side-label">BOUTIQUE</div>', unsafe_allow_html=True)
    for label, icon in [("Tableau de bord", ":material/dashboard:"), ("Import CSV", ":material/upload:")]:
        st.button(label, icon=icon, key=f"nav_{label}", type="primary" if st.session_state.page == label else "secondary", use_container_width=True, on_click=set_page, args=(label,))
    st.markdown('<div class="side-label">LABORATOIRE</div>', unsafe_allow_html=True)
    for label, icon in [("Nouvelle simulation", ":material/science:"), ("Hypothèses IA", ":material/tune:"), ("Résultats", ":material/bar_chart:")]:
        st.button(label, icon=icon, key=f"nav_{label}", type="primary" if st.session_state.page == label else "secondary", use_container_width=True, on_click=set_page, args=(label,))
    st.markdown('<div class="store-footer"><div class="store-card"><div class="store-icon"><svg width="25" height="25" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 9.5h18l-1.6-5H4.6L3 9.5Z" stroke="#62E1F3" stroke-width="1.7" stroke-linejoin="round"/><path d="M4 10v10h16V10M8 20v-6h5v6M3 9.5c0 1.4 1 2.5 2.3 2.5S8 10.9 8 9.5c0 1.4 1 2.5 2.3 2.5s2.3-1.1 2.3-2.5c0 1.4 1 2.5 2.3 2.5s2.3-1.1 2.3-2.5c0 1.4 1 2.5 2.3 2.5S21 10.9 21 9.5" stroke="#62E1F3" stroke-width="1.7" stroke-linejoin="round"/></svg></div><div><div class="store-name">Atelier Rivage</div><div class="store-kind">Boutique de vêtements</div></div></div><div class="demo-status"><i>●</i>Données de démonstration</div></div>', unsafe_allow_html=True)

page = st.session_state.page
sales = st.session_state.sales_df.copy()
has_price = "price" in sales and sales["price"].notna().any()
sales["line_total"] = sales["total"] if "total" in sales else sales["price"] * sales["quantity"] if has_price else 0

breadcrumb = {
    "Tableau de bord": ("Boutique", "Tableau de bord"),
    "Import CSV": ("Boutique", "Import CSV"),
    "Nouvelle simulation": ("Laboratoire", "Nouvelle simulation"),
    "Hypothèses IA": ("Laboratoire", "Hypothèses IA"),
    "Résultats": ("Laboratoire", "Résultats"),
}[page]
month_fr = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
first, last = sales.date.min(), sales.date.max()
period_label = f"▦　{first.day}–{last.day} {month_fr[last.month-1]} {last.year}" if first.month == last.month and first.year == last.year else f"▦　{first.day} {month_fr[first.month-1]} – {last.day} {month_fr[last.month-1]} {last.year}"
st.markdown(f'<div class="topbar"><div class="crumb">{breadcrumb[0]}　<span style="color:#9aabc2">›</span>　<b>{breadcrumb[1]}</b></div><div class="period">{period_label}</div></div>', unsafe_allow_html=True)

def go(page_name):
    st.session_state.page = page_name

def product_stats(product):
    rows = sales[sales["product"] == product]
    units = int(rows.quantity.sum())
    price = float((rows.price * rows.quantity).sum() / units) if units and "price" in rows else 0
    return rows, units, price

def render_stepper(active):
    items=[]
    for i,title in enumerate(STEPS):
        state="done" if i<active else "current" if i==active else ""
        number="✓" if i<active else str(i+1)
        items.append(f'<div class="wizard-step {state}"><span class="wizard-number">{number}</span><span>{title}</span></div>')
    st.markdown(f'<div class="wizard-progress"><div class="wizard-steps">{"".join(items)}</div><div class="wizard-mobile">Étape {active+1} sur 5 <span>· {STEPS[active]}</span></div></div>',unsafe_allow_html=True)

def render_dashboard():
    revenue = float(sales.line_total.sum())
    units = int(sales.quantity.sum())
    avg = revenue / units if units else 0
    ref_count = sales.reference.nunique()
    with st.container(key="dashboard_hero"):
        st.markdown('<div class="eyebrow">●　APERÇU DE LA BOUTIQUE</div><h1>Bonjour Karim</h1><p>Voici les performances d’Atelier Rivage et vos dernières simulations.</p>', unsafe_allow_html=True)
        if st.button("＋　Nouvelle simulation", type="primary", key="new_from_home"):
            st.session_state.wizard_step = 1
            go("Nouvelle simulation")
            st.rerun()
    st.markdown("## Indicateurs clés")
    avg_display = f"{avg:,.2f} €".replace(",", " ").replace(".", ",")
    date_range = f"{sales.date.min().day:02d}–{sales.date.max().day:02d} {month_fr[sales.date.max().month-1]} {sales.date.max().year}"
    stats = [("Chiffre d’affaires", money(revenue), f"{ref_count} références analysées"), ("Articles vendus", f"{units:,}".replace(",", " "), date_range), ("Prix moyen par article", avg_display, "Prix pondéré par les quantités")]
    st.markdown('<div class="stats-grid">'+''.join(f'<div class="stat"><div class="stat-label">{label}</div><div class="stat-value">{value}</div><span class="muted">{extra}</span></div>' for label,value,extra in stats)+'</div>', unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([1.55, 1])
    with left:
        with st.container(key="dashboard_sales"):
            st.markdown('<h3>Évolution des ventes</h3><span class="muted">Chiffre d’affaires par jour · juin 2025</span>', unsafe_allow_html=True)
            daily = sales.groupby(sales.date.dt.date).line_total.sum().rename("Chiffre d’affaires").reset_index().rename(columns={"date":"Date", "index":"Date"})
            fig = px.area(daily, x="Date", y="Chiffre d’affaires", color_discrete_sequence=["#1674f5"])
            fig.update_traces(line_width=3, fillcolor="rgba(22,116,245,.13)")
            fig.update_layout(height=320, margin=dict(l=0, r=8, t=16, b=0), paper_bgcolor="white", plot_bgcolor="white", font_color="#607392", xaxis_title=None, yaxis_title=None, showlegend=False)
            fig.update_yaxes(gridcolor="#e7edf7", tickprefix="€ ", zeroline=False)
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    with right:
        with st.container(key="dashboard_history"):
            st.markdown('<h3>Simulations récentes</h3><span class="muted">Vos dernières décisions mises à l’épreuve.</span><hr>', unsafe_allow_html=True)
            if st.session_state.history:
                for entry in reversed(st.session_state.history[-4:]):
                    delta = entry["delta"]
                    st.markdown(f'**{entry["title"]}**　<span class="badge {"badge-red" if delta<0 else ""}">{delta:+.1%}</span><br><span class="muted">{entry["date"]} · {entry["n"]:,} scénarios</span>'.replace(",", " "), unsafe_allow_html=True)
                    st.markdown("<hr>", unsafe_allow_html=True)
            else:
                st.markdown("Aucune simulation enregistrée pour cette session.")
                st.caption("Lancez un scénario pour retrouver ici vos derniers résultats.")
    st.markdown('<div class="card">📄　<b>Source : '+st.session_state.source_name+f'</b>　<span class="muted">{len(sales)} lignes · {ref_count} références · données du {sales.date.min():%d/%m/%Y} au {sales.date.max():%d/%m/%Y}</span></div>', unsafe_allow_html=True)

def render_import():
    st.markdown('<div class="mini-label">DONNÉES DE VENTE</div>', unsafe_allow_html=True)
    st.title("Importer vos ventes")
    st.markdown('<p class="muted">Ajoutez un fichier CSV pour ancrer vos simulations dans les ventes réelles de votre boutique.</p>', unsafe_allow_html=True)
    col, help_col = st.columns([1.7, 1])
    with col:
        st.markdown('<div class="card"><h2>Importer un fichier CSV</h2>', unsafe_allow_html=True)
        upload = st.file_uploader("Glissez-déposez votre fichier ou sélectionnez-le", type=["csv"], label_visibility="visible", help="Formats de colonnes français et anglais acceptés.")
        if upload:
            try:
                preview, note = load_sales_csv(upload)
                st.session_state.csv_preview = preview
                st.session_state.csv_note = note
                st.session_state.csv_name = upload.name
            except ValueError as exc:
                st.error(str(exc))
        st.markdown("</div>", unsafe_allow_html=True)
    with help_col:
        st.markdown('<div class="card"><div class="mini-label">FORMAT ATTENDU</div><h2>Colonnes reconnues</h2><p class="muted">Une ligne par article ou lot vendu. Date et quantité sont requises.</p><span class="badge">Date</span>　<span class="badge">Produit</span>　<span class="badge">Quantité</span>　<span class="badge">Prix</span><hr><span class="muted">Exemple : 30/06/2025 · T-shirt Rivage · 2 · 35,00 €</span></div>', unsafe_allow_html=True)
    preview = st.session_state.get("csv_preview", sales)
    name = st.session_state.get("csv_name", st.session_state.source_name)
    st.write("")
    st.markdown(f'<div class="card"><h2>Aperçu des ventes</h2><p class="muted">Fichier actif : {name} · {len(preview)} lignes · {preview.reference.nunique()} références　<span class="badge">✓ Fichier validé</span></p>', unsafe_allow_html=True)
    view = preview.copy()
    view["date"] = view.date.dt.strftime("%d/%m/%Y")
    if "price" not in view: view["price"] = np.nan
    view["total"] = view["price"] * view["quantity"]
    view = view.rename(columns={"date":"Date", "product":"Produit", "reference":"Référence", "quantity":"Quantité", "price":"Prix unitaire", "total":"Total"})
    st.dataframe(view[["Date", "Produit", "Référence", "Quantité", "Prix unitaire", "Total"]].head(8), use_container_width=True, hide_index=True, column_config={"Prix unitaire":st.column_config.NumberColumn(format="%.2f €"),"Total":st.column_config.NumberColumn(format="%.2f €")})
    if "csv_preview" in st.session_state:
        if st.button("Utiliser ces données", type="primary"):
            st.session_state.sales_df = preview
            st.session_state.source_name = name
            st.session_state.pop("csv_preview", None)
            st.success("Ventes chargées. Le tableau de bord et les simulations utilisent ces données.")
            st.rerun()
    else:
        st.caption("Le jeu de démonstration est actif. Importez votre CSV pour le remplacer.")
    st.markdown("</div>", unsafe_allow_html=True)

def render_wizard():
    active = {"Nouvelle simulation":2, "Hypothèses IA":3, "Résultats":4}[page]
    st.markdown('<div class="mini-label">'+("NOUVELLE SIMULATION" if active==2 else "PRÉPARATION DE LA SIMULATION" if active==3 else "RÉSULTATS DE SIMULATION")+'</div>', unsafe_allow_html=True)
    st.title("Décrivez votre décision" if active==2 else "Vérifiez les hypothèses IA" if active==3 else "L’impact de votre décision")
    if active==4 and "result" in st.session_state:
        dec = st.session_state.validated_decision
        st.markdown(f'<p class="muted">Hausse de prix de {((dec["new_price"]/dec["current_price"])-1)*100:.1f} % · {st.session_state.active_product} · Projection sur 30 jours.</p>', unsafe_allow_html=True)
    elif active==2:
        st.markdown('<p class="muted">Formulez votre idée : Decision Lab en tirera des hypothèses que vous pourrez ajuster.</p>', unsafe_allow_html=True)
    elif active==3:
        st.markdown('<p class="muted">Ajustez les valeurs proposées à partir de votre décision et des ventes passées.</p>', unsafe_allow_html=True)
    render_stepper(active)
    if active == 2:
        product_names = sorted(sales["product"].dropna().astype(str).unique().tolist())
        default = st.session_state.active_product if st.session_state.active_product in product_names else product_names[0]
        left, right = st.columns([2, .95])
        with left:
            st.markdown('<div class="card"><h2>Quelle décision voulez-vous tester ?</h2><p class="muted">Précisez la décision et le produit concerné. Les détails chiffrés cadrent la simulation.</p>', unsafe_allow_html=True)
            product = st.selectbox("Produit ciblé", product_names, index=product_names.index(default))
            prompt = st.text_area("Votre décision", value=st.session_state.get("prompt", f"Augmenter le prix de mon produit de 10 %\nProduit ciblé : {product}."), height=135, label_visibility="collapsed")
            st.caption("Indiquez le changement envisagé et sa cible.")
            st.markdown("**Autres décisions à tester**")
            a,b = st.columns(2)
            if a.button("Proposer une remise de 15 %"): st.info("La version actuelle simule les hausses de prix. Choisissez une hausse dans la description.")
            if b.button("Augmenter le stock de 20 %"): st.info("Le stock n’est pas encore modélisé ; la simulation porte sur la demande et le prix.")
            back, next_col = st.columns(2)
            with back:
                if st.button("← Retour à l’import"): go("Import CSV");st.rerun()
            with next_col:
                if st.button("Analyser la décision →", type="primary"):
                    try:
                        decision, mode = analyze(prompt)
                        _, units, price = product_stats(product)
                        increase = re.search(r"(\d+(?:[.,]\d+)?)\s*%", prompt)
                        rate = float(increase.group(1).replace(",", ".")) if increase else 10
                        if rate <= 0: raise ValueError("La maquette actuelle prend en charge les scénarios de hausse de prix.")
                        if not units or not price: raise ValueError("Le produit doit avoir des quantités et des prix valides.")
                        raw = decision.model_dump()
                        raw.update(current_price=round(price, 2), new_price=round(price*(1+rate/100),2), monthly_sales=units)
                        raw["unit_cost"] = min(round(price*.55,2), round(price*.99,2))
                        raw["origins"].update(current_price="Prix moyen pondéré du CSV", new_price=f"Calculé : +{rate:g} %", monthly_sales=f"Quantités du CSV : {units}", unit_cost="Estimation de démonstration : 55 % du prix")
                        raw["sales_uncertainty_pct"] = 10
                        st.session_state.decision = raw
                        st.session_state.prompt = prompt
                        st.session_state.active_product = product
                        st.session_state.parse_mode = mode
                        go("Hypothèses IA")
                        st.rerun()
                    except Exception as exc: st.error(f"Vérifiez la décision : {exc}")
            st.markdown("</div>", unsafe_allow_html=True)
        with right:
            _, units, price = product_stats(product)
            st.markdown(f'<div class="card"><div class="mini-label">DONNÉES DE RÉFÉRENCE</div><h2>Base de simulation</h2><p class="muted">Les ventes importées servent de point de départ.</p><hr><b>Produit ciblé</b><br>{product}<br><br><b>Horizon de projection</b><br>30 jours<br><br><b>Ventes de référence</b><br>{units} articles<br><br><b>Prix de référence</b><br>{price:.2f} €<br><br><span class="badge">✓ Données chargées</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="callout">ⓘ　<b>Vous gardez la main</b><br>Vous pourrez modifier les hypothèses générées avant de lancer le calcul.</div>', unsafe_allow_html=True)
    elif active == 3:
        if "decision" not in st.session_state:
            st.info("Décrivez d’abord une décision.")
            if st.button("Décrire ma décision"): go("Nouvelle simulation");st.rerun()
            return
        raw = st.session_state.decision
        left, right = st.columns([1.75, .85])
        with left:
            with st.container(key="assumptions_form"):
                st.markdown(f'<div class="mini-label">DÉCISION ANALYSÉE</div><h3>{st.session_state.prompt}</h3><hr><h2>Variables modifiables</h2>', unsafe_allow_html=True)
                with st.form("assumptions"):
                    pcol, ncol = st.columns(2)
                    current = pcol.number_input("Prix actuel (€)", min_value=.01, value=float(raw["current_price"]), step=.5, key="wiz_current")
                    new = ncol.number_input("Nouveau prix (€)", min_value=.01, value=float(raw["new_price"]), step=.5, key="wiz_new")
                    dcol, ucol = st.columns(2)
                    demand = dcol.number_input("Variation de la demande (%)", min_value=-90., max_value=0., value=-5., step=.5, key="wiz_demand", help="Baisse moyenne estimée des ventes quand le prix augmente.")
                    e = ucol.number_input("Incertitude sur la demande (pts)", min_value=0., max_value=30., value=9.75, step=.25, key="wiz_unc")
                    with st.expander("Hypothèses avancées"):
                        scol, ccol = st.columns(2)
                        sales_units = scol.number_input("Ventes sur la période", min_value=1, value=int(raw["monthly_sales"]), step=1, key="wiz_sales")
                        cost = ccol.number_input("Coût estimé par article (€)", min_value=0., max_value=float(current*.99), value=min(float(raw["unit_cost"]),float(current*.99)), step=.5, key="wiz_cost")
                        n = st.select_slider("Nombre de scénarios", [1000,5000,10000], value=10000, key="wiz_n")
                        seed = st.number_input("Graine reproductible", min_value=0, value=42, key="wiz_seed")
                    st.caption("Prix et quantités viennent du CSV. Le coût unitaire reste une estimation à vérifier.")
                    submitted = st.form_submit_button("Lancer la simulation →", type="primary", use_container_width=True)
            if submitted:
                if new <= current: st.error("Le nouveau prix doit dépasser le prix actuel.")
                else:
                    elasticity = float(np.log(max(1+demand/100,.01))/np.log(new/current))
                    elasticity = float(np.clip(elasticity,-5,0))
                    uncertainty = min(3., float((e/100)/max(abs(np.log(new/current)),.01)))
                    try:
                        decision = Decision.model_validate({**raw,"current_price":current,"new_price":new,"unit_cost":cost,"monthly_sales":sales_units,"elasticity":elasticity,"uncertainty":uncertainty,"sales_uncertainty_pct":10})
                        st.session_state.validated_decision = decision.model_dump()
                        st.session_state.result = simulate(decision,n=int(n),seed=int(seed))
                        st.session_state.result_seed = int(seed)
                        mean_revenue = st.session_state.result.summary["scenario_mean_revenue"]
                        baseline_revenue = st.session_state.result.summary["baseline_revenue"]
                        st.session_state.history.append({"title":f"Hausse de prix · {st.session_state.active_product}","delta":mean_revenue/max(baseline_revenue,1)-1,"date":pd.Timestamp.now().strftime("%d %b %Y"),"n":int(n)})
                        go("Résultats")
                        st.rerun()
                    except Exception as exc: st.error(f"Vérifiez les hypothèses : {exc}")
        with right:
            _, units, price = product_stats(st.session_state.active_product)
            st.markdown(f'<div class="card"><div class="mini-label">PARAMÈTRES DU CALCUL</div><h2>Référence</h2><hr>Méthode <b style="float:right">Monte Carlo</b><hr>Scénarios <b style="float:right">10 000</b><hr>Horizon <b style="float:right">30 jours</b><hr>CA de référence <b style="float:right">{money(units*price)}</b></div><div class="callout"><b>Une hypothèse, pas une prédiction</b><br>Vérifiez la réaction estimée de vos clients avant d’interpréter les résultats.</div>', unsafe_allow_html=True)
    else:
        if "result" not in st.session_state:
            st.info("Lancez une simulation pour afficher ses résultats.")
            if st.button("Préparer une simulation"): go("Nouvelle simulation");st.rerun()
            return
        result = st.session_state.result
        summary = result.summary
        decision = Decision.model_validate(st.session_state.validated_decision)
        mean_rev = summary["scenario_mean_revenue"]
        ref_rev = summary["baseline_revenue"]
        rev_delta = result.samples.scenario_revenue - result.samples.baseline_revenue
        prob_up = float((rev_delta > 0).mean())
        p10,p50,p90 = np.percentile(result.samples.scenario_revenue,[10,50,90])
        st.markdown(f'<p class="muted">Hausse de prix · {st.session_state.active_product} · Projection sur 30 jours.</p>', unsafe_allow_html=True)
        st.markdown("## Chiffre d’affaires simulé")
        st.caption(f"{summary['n']:,} scénarios · CA de référence : {money(ref_rev)}".replace(",", " "))
        result_cards = [("Résultat moyen",money(mean_rev),mean_rev/max(ref_rev,1)-1,"vs référence",False),("Scénario favorable",money(p90),p90/max(ref_rev,1)-1,"90e percentile",False),("Scénario défavorable",money(p10),p10/max(ref_rev,1)-1,"10e percentile",True)]
        st.markdown('<div class="stats-grid">'+''.join(f'<div class="stat"><div class="stat-label">{label}</div><div class="stat-value">{value}</div><span class="badge {"badge-red" if bad else ""}">{pct:+.1%}</span>　<span class="muted">{sub}</span></div>' for label,value,pct,sub,bad in result_cards)+'</div>',unsafe_allow_html=True)
        left,right = st.columns([1.55,1])
        with left:
            with st.container(key="results_distribution"):
                st.markdown('<h2>Distribution Monte Carlo</h2><span class="muted">Fréquence des scénarios par chiffre d’affaires</span>', unsafe_allow_html=True)
                fig = px.histogram(result.samples,x="scenario_revenue",nbins=28,histnorm="percent",color_discrete_sequence=["#1674f5"])
                fig.add_vline(x=ref_rev,line_dash="dash",line_color="#0b1838",annotation_text="Référence")
                fig.update_layout(height=355,margin=dict(l=0,r=10,t=20,b=0),paper_bgcolor="white",plot_bgcolor="white",font_color="#607392",xaxis_title="Chiffre d’affaires (€)",yaxis_title="Scénarios (%)",showlegend=False)
                fig.update_xaxes(tickprefix="€ ",gridcolor="#e7edf7")
                fig.update_yaxes(gridcolor="#e7edf7",ticksuffix=" %")
                st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
                st.markdown(f'<span class="badge">Probabilité de hausse du CA : {prob_up:.0%}</span><br><br><span class="muted">Médiane : {money(p50)} · Référence : {money(ref_rev)}</span>',unsafe_allow_html=True)
        with right:
            with st.container(key="results_sensitivity"):
                st.markdown('<h2>Analyse de sensibilité</h2><span class="muted">Facteurs associés à la variation de marge simulée.</span>',unsafe_allow_html=True)
                sens=result.sensitivity.sort_values("Influence absolue",ascending=True)
                fig2=px.bar(sens,x="Influence absolue",y="Hypothèse",orientation="h",color_discrete_sequence=["#1674f5"])
                fig2.update_layout(height=220,margin=dict(l=0,r=0,t=12,b=0),paper_bgcolor="white",plot_bgcolor="white",xaxis_title="Influence relative (corrélation)",yaxis_title=None,showlegend=False)
                st.plotly_chart(fig2,use_container_width=True,config={"displayModeBar":False})
                st.markdown(f'<div class="callout"><b>Chance d’améliorer la marge : {summary["probability_improve"]:.0%}</b><br>Résultat moyen de marge : {money(summary["scenario_mean_margin"])} / mois.<br><br>Le chiffre d’affaires exclut les coûts et les marges.</div>',unsafe_allow_html=True)
        st.markdown("### Impact sur la marge")
        a,b,c=st.columns(3)
        a.metric("Marge de référence",money(summary["baseline_margin"]))
        b.metric("Marge simulée moyenne",money(summary["scenario_mean_margin"]))
        c.metric("Variation moyenne",money(summary["mean"]),f"P5 {summary['p5']:+,.0f} € · P95 {summary['p95']:+,.0f} €")
        st.caption("Projection de chiffre d’affaires sur 30 jours, hors coûts et marges. La simulation ne tient pas compte des stocks, de la saisonnalité ou de la concurrence.")
        b1,b2=st.columns([1,1])
        with b1:
            if st.button("← Ajuster les hypothèses"): go("Hypothèses IA");st.rerun()
        with b2:
            if st.button("＋ Rejouer le scénario",type="primary"): go("Nouvelle simulation");st.session_state.wizard_step=1;st.rerun()
        report=(f"# Decision Lab — résultats\n\nScénarios : {summary['n']}\n\nCA référence : {ref_rev:.2f} €\n\nCA simulé moyen : {mean_rev:.2f} €\n\nP10 : {p10:.2f} € · Médiane : {p50:.2f} € · P90 : {p90:.2f} €\n\nProbabilité simulée de hausse du CA : {prob_up:.1%}\n\n{explain(summary)}\n\nCes résultats sont des scénarios, pas une prédiction.")
        dl1,dl2=st.columns(2)
        dl1.download_button("Télécharger le rapport",report,file_name="decision-lab-rapport.md",mime="text/markdown",use_container_width=True)
        dl2.download_button("Exporter les scénarios CSV",result.samples.to_csv(index=False).encode("utf-8-sig"),file_name="decision-lab-simulations.csv",mime="text/csv",use_container_width=True)

if page == "Tableau de bord":
    render_dashboard()
elif page == "Import CSV":
    render_import()
else:
    render_wizard()

st.markdown("<br>", unsafe_allow_html=True)
st.caption("Mode démonstration sans API · Les hypothèses estimées sont signalées · Données conservées en mémoire le temps de la session.")
