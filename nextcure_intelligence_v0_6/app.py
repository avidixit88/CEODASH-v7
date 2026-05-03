"""NextCure Intelligence System - Iteration 6 strategy intelligence build.

Run with:
    streamlit run app.py
"""

from __future__ import annotations

import time

import pandas as pd
import streamlit as st

from engines.prototype_runner import run_prototype_analysis
from ui.charts import capital_flow_chart, catalyst_priority_chart, channel_momentum_chart, peer_bar_chart, relative_performance_chart, technical_stock_chart
from ui.layout import render_hero, render_insights, render_kpi_cards, render_watch_items
from ui.styles import inject_global_styles

st.set_page_config(
    page_title="NextCure Intelligence System",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_global_styles()

if "analysis_started" not in st.session_state:
    st.session_state.analysis_started = False
if "results" not in st.session_state:
    st.session_state.results = None
if "selected_technical_ticker" not in st.session_state:
    st.session_state.selected_technical_ticker = "NXTC"

render_hero()
st.write("")

left, right = st.columns([0.62, 0.38], gap="large")
with left:
    st.markdown(
        """
        <div class="card">
            <div class="section-title" style="margin-top:0;">One-button operating model</div>
            <div class="muted">
                No tuning panel, no analyst-style clutter. Michael opens the dashboard, presses START ANALYSIS,
                and receives a polished market-positioning readout built from backend defaults.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with right:
    if st.button("START ANALYSIS", type="primary"):
        st.session_state.analysis_started = True
        progress = st.progress(0, text="Initializing market positioning layer...")
        steps = [
            "Comparing NXTC to XBI and QQQ...",
            "Constructing peer landscape...",
            "Calculating relative performance...",
            "Building six-month technical charts...",
            "Applying RSI and MACD overlays...",
            "Classifying 30D / 60D / Quarterly 90D trend posture...",
            "Analyzing peer and ADC capital-flow channels...",
            "Mapping catalyst and capital-flow intelligence...",
            "Scoring market window and regime quality...",
            "Building strategy and scenario outlook...",
            "Generating executive readout...",
        ]
        for idx, step in enumerate(steps, start=1):
            time.sleep(0.22)
            progress.progress(idx / len(steps), text=step)
        st.session_state.results = run_prototype_analysis()
        progress.empty()
        st.rerun()

if st.session_state.analysis_started and st.session_state.results is not None:
    results = st.session_state.results
    st.write("")
    render_kpi_cards(results.kpis)
    st.write("")

    overview, technicals, peers, channels, catalysts, strategy, rhythm = st.tabs([
        "Executive Summary",
        "Stock Technicals",
        "Peer Landscape",
        "Channel Intelligence",
        "Catalyst & Capital",
        "Strategy & Timing",
        "Market Rhythm",
    ])

    with overview:
        if getattr(results, "using_real_data", False):
            st.success("Live market data engine active for this run.")
        else:
            st.warning("Prototype fallback data is showing because live benchmark data was unavailable in this environment.")
        render_watch_items(getattr(results, "watch_items", None) or [])
        render_insights(results.insights)
        st.plotly_chart(relative_performance_chart(results.performance), use_container_width=True)
        rt = getattr(results, "return_table", None)
        if rt is not None and not rt.empty:
            with st.expander("Return table: 1D / 5D / 30D / 60D / Quarterly 90D"):
                st.dataframe(rt, use_container_width=True, hide_index=True)

    with technicals:
        st.markdown('<div class="section-title">Six-Month Stock Technicals</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="muted" style="margin-bottom: .85rem;">
                CEO-facing technical view: actual price structure first, then RSI and MACD underneath. These are not exposed as system toggles;
                the backend decides the standard six-month lookback and indicator stack.
            </div>
            """,
            unsafe_allow_html=True,
        )
        priority_order = ["NXTC", "XBI", "QQQ", "GSK", "MRK", "DSNKY", "AZN", "GILD", "GMAB", "ZYME", "DAWN", "ADCT"]
        tickers = [t for t in priority_order if t in results.technicals]
        if st.session_state.selected_technical_ticker not in results.technicals:
            st.session_state.selected_technical_ticker = "NXTC" if "NXTC" in results.technicals else tickers[0]

        for start in range(0, len(tickers), 4):
            cols = st.columns(4)
            for col, ticker in zip(cols, tickers[start:start + 4]):
                df = results.technicals[ticker]
                latest_close = df["Close"].iloc[-1]
                latest_rsi = df["RSI14"].iloc[-1]
                with col:
                    if st.button(f"{ticker}", key=f"ticker_{ticker}"):
                        st.session_state.selected_technical_ticker = ticker
                    st.markdown(
                        f"""
                        <div class="ticker-card">
                            <div class="ticker-symbol">{ticker}</div>
                            <div class="ticker-read">Close {latest_close:.2f} · RSI {latest_rsi:.0f}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
        selected = st.session_state.selected_technical_ticker
        st.plotly_chart(technical_stock_chart(results.technicals[selected], selected), use_container_width=True)

    with peers:
        st.markdown('<div class="section-title">Peer Momentum Map</div>', unsafe_allow_html=True)
        if getattr(results, "using_real_data", False):
            st.markdown(
                """
                <div class="muted" style="margin-bottom: .85rem;">
                    Real six-month market data is now feeding the peer table. Missing tickers are skipped safely on the backend.
                </div>
                """,
                unsafe_allow_html=True,
            )
        if results.peer_table.empty:
            st.info("Peer table is unavailable because no peer market data returned usable history.")
        else:
            st.plotly_chart(peer_bar_chart(results.peer_table), use_container_width=True)
            st.dataframe(results.peer_table, use_container_width=True, hide_index=True)

        bundle = getattr(results, "data_bundle", None)
        if bundle is not None and bundle.failures:
            with st.expander("Data gaps safely handled"):
                st.write(bundle.failures)


    with channels:
        st.markdown('<div class="section-title">Channel Intelligence</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="muted" style="margin-bottom: .85rem;">
                Backend-classified channels for direct read-through, ADC capital flow, ovarian cancer, and separate Alzheimer’s / bone disease side lanes.
                The chart uses 30D average performance as the bar and 5D average performance as the marker, while the table preserves the Quarterly 90D view for quarter-like context.
            </div>
            """,
            unsafe_allow_html=True,
        )
        channel_table = getattr(results, "channel_table", None)
        if channel_table is None or channel_table.empty:
            st.info("Channel intelligence is unavailable because peer market data did not return usable history.")
        else:
            st.plotly_chart(channel_momentum_chart(channel_table), use_container_width=True)
            st.dataframe(channel_table, use_container_width=True, hide_index=True)


    with catalysts:
        st.markdown('<div class="section-title">Catalyst & Capital Intelligence</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="muted" style="margin-bottom: .85rem;">
                v0.6 translates catalyst rows into meaning: phase, current positioning, read-through, and what Michael should actually watch.
                Manual catalyst curation is still only a bridge; the backend ingestion hook remains ready for future scraping/API feeds.
            </div>
            """,
            unsafe_allow_html=True,
        )

        cards = getattr(results, "catalyst_cards", None) or []
        if cards:
            ccols = st.columns(len(cards))
            for col, card in zip(ccols, cards):
                with col:
                    st.markdown(
                        f"""
                        <div class="card">
                            <div class="metric-label">{card['label']}</div>
                            <div class="metric-value" style="font-size:1.2rem;">{card['value']}</div>
                            <div class="muted" style="font-size:.82rem;">{card['caption']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        catalyst_insights = getattr(results, "catalyst_insights", None) or []
        capital_insights = getattr(results, "capital_flow_insights", None) or []
        event_insights = getattr(results, "event_reaction_insights", None) or []
        cols = st.columns(3)
        with cols[0]:
            st.markdown('<div class="section-title" style="font-size:1rem;">Catalyst Meaning</div>', unsafe_allow_html=True)
            for line in catalyst_insights[:4]:
                st.markdown(f'<div class="insight">{line}</div>', unsafe_allow_html=True)
        with cols[1]:
            st.markdown('<div class="section-title" style="font-size:1rem;">Capital Flow</div>', unsafe_allow_html=True)
            for line in capital_insights[:4]:
                st.markdown(f'<div class="insight">{line}</div>', unsafe_allow_html=True)
        with cols[2]:
            st.markdown('<div class="section-title" style="font-size:1rem;">Event Reaction</div>', unsafe_allow_html=True)
            for line in event_insights[:4]:
                st.markdown(f'<div class="insight">{line}</div>', unsafe_allow_html=True)

        catalyst_table = getattr(results, "catalyst_table", None)
        capital_table = getattr(results, "capital_flow_table", None)
        event_table = getattr(results, "event_reaction_table", None)
        left_col, right_col = st.columns(2, gap="large")
        with left_col:
            if catalyst_table is not None and not catalyst_table.empty:
                st.plotly_chart(catalyst_priority_chart(catalyst_table), use_container_width=True)
                display_cols = ["ticker", "company", "asset", "target", "phase", "market_positioning", "expected_timing", "impact", "read_through", "what_it_means"]
                st.dataframe(catalyst_table[display_cols], use_container_width=True, hide_index=True)
            else:
                st.info("No catalyst records are currently available.")
        with right_col:
            if capital_table is not None and not capital_table.empty:
                st.plotly_chart(capital_flow_chart(capital_table), use_container_width=True)
                st.dataframe(capital_table, use_container_width=True, hide_index=True)
            else:
                st.info("Capital-flow analysis is unavailable because channel data is incomplete.")

        if event_table is not None and not event_table.empty:
            with st.expander("Event reaction table"):
                st.dataframe(event_table, use_container_width=True, hide_index=True)

        backlog = getattr(results, "ingestion_backlog", None)
        if backlog is not None and not backlog.empty:
            with st.expander("Future backend ingestion hook"):
                st.markdown(
                    """
                    This is intentionally hidden behind the scenes for now. It documents where automated scraping/API ingestion will plug in later,
                    while the CEO-facing surface remains simple.
                    """
                )
                st.dataframe(backlog, use_container_width=True, hide_index=True)


    with strategy:
        st.markdown('<div class="section-title">Strategy & Timing Intelligence</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="muted" style="margin-bottom: .85rem;">
                Corporate strategy timing layer: market regime, window score, suggested actions, and scenario watch cases.
                This is not trading advice; it is CEO communication and investor-outreach context.
            </div>
            """,
            unsafe_allow_html=True,
        )
        regime = getattr(results, "market_regime", None)
        score = getattr(results, "window_score", None)
        strat = getattr(results, "strategy_summary", None)
        scenarios = getattr(results, "scenario_outlook", None) or []

        if regime and score:
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f'<div class="card"><div class="metric-label">Window Score</div><div class="metric-value">{score.score:.1f}/10</div><div class="muted">{score.label}</div></div>', unsafe_allow_html=True)
            with c2:
                st.markdown(f'<div class="card"><div class="metric-label">Biotech Regime</div><div class="metric-value" style="font-size:1.2rem;">{regime.biotech_regime}</div><div class="muted">XBI 30D/90D posture</div></div>', unsafe_allow_html=True)
            with c3:
                st.markdown(f'<div class="card"><div class="metric-label">ADC Regime</div><div class="metric-value" style="font-size:1.2rem;">{regime.adc_regime}</div><div class="muted">ADC capital-flow lane</div></div>', unsafe_allow_html=True)
            with c4:
                st.markdown(f'<div class="card"><div class="metric-label">NXTC Regime</div><div class="metric-value" style="font-size:1.05rem;">{regime.nxtc_regime}</div><div class="muted">Relative to sector</div></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="insight"><b>Window Interpretation:</b> {score.interpretation}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="insight"><b>Regime Read:</b> {regime.combined_read}</div>', unsafe_allow_html=True)

            comp_df = pd.DataFrame([{"Component": k, "Score": v} for k, v in score.components.items()])
            st.dataframe(comp_df, use_container_width=True, hide_index=True)

        if strat:
            left, right = st.columns(2, gap="large")
            with left:
                st.markdown('<div class="section-title" style="font-size:1rem;">Suggested Actions</div>', unsafe_allow_html=True)
                for action in strat.suggested_actions:
                    st.markdown(f'<div class="insight">{action}</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="insight"><b>Press Timing:</b> {strat.press_timing}</div>', unsafe_allow_html=True)
            with right:
                st.markdown('<div class="section-title" style="font-size:1rem;">Watch Items</div>', unsafe_allow_html=True)
                for item in strat.watch_items:
                    st.markdown(f'<div class="insight">{item}</div>', unsafe_allow_html=True)

        if scenarios:
            st.markdown('<div class="section-title" style="font-size:1rem;">Scenario Outlook</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(scenarios), use_container_width=True, hide_index=True)


    with rhythm:
        st.markdown('<div class="section-title">Early Time-Cycle Overlay</div>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="card">
                <div class="muted">
                    Prototype placeholder: this section will show recurring biotech momentum windows, catalyst-adjacent
                    performance rhythm, and capital-market timing context. In Iteration 3/4, this will be fed by real
                    price history and event windows rather than mock commentary.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
else:
    st.write("")
    st.markdown(
        """
        <div class="card">
            <div class="section-title" style="margin-top:0;">What this prototype demonstrates</div>
            <div class="muted">
                Iteration 6 now combines the premium START workflow with real market data, explicit 30D / 60D / Quarterly 90D return windows,
                peer-channel classification, catalyst meaning, capital-flow intelligence, market window scoring, scenario outlook, and a CEO-readable strategy engine. The interaction remains one-button and backend-driven.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
