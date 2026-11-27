import json
import os
import re
from datetime import datetime

import streamlit as st

from pipeline import run_research_pipeline


STAGES = [
    ("search", "Discover", "Search the web for current, relevant sources.", "01"),
    ("reader", "Read", "Select and deeply read a source page.", "02"),
    ("writer", "Synthesize", "Turn the gathered research into a structured report.", "03"),
    ("critic", "Review", "Evaluate the report and surface improvements.", "04"),
]
REQUIRED_KEYS = ("TAVILY_API_KEY", "OPENROUTER_API_KEY")

st.set_page_config(
    page_title="Research Studio",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
    :root { --ink: #e8edf5; --muted: #8d9aad; --line: #202a39; --accent: #94f0ca; }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp { background: #0c1119; color: var(--ink); }
    [data-testid="stSidebar"] { background: #101722; border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] > div:first-child { padding-top: 1.5rem; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; letter-spacing: -0.035em; }
    h1 { font-size: clamp(2.5rem, 5vw, 4.4rem) !important; line-height: 1.04 !important; }
    [data-testid="stMetric"] { background: #121b27; border: 1px solid var(--line); padding: 1rem 1.15rem; border-radius: 14px; }
    [data-testid="stMetricLabel"] { color: var(--muted); }
    [data-testid="stMetricValue"] { font-family: 'Manrope', sans-serif; }
    .hero-kicker { color: var(--accent); font-size: .75rem; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; }
    .hero-copy { max-width: 720px; color: #aab5c5; font-size: 1.08rem; line-height: 1.7; }
    .eyebrow { color: var(--muted); font-size: .74rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; }
    .stage-title { font-family: 'Manrope', sans-serif; font-size: 1.05rem; font-weight: 700; }
    .stage-desc { color: var(--muted); font-size: .88rem; margin-top: .2rem; }
    .status-pill { display: inline-block; border: 1px solid #354153; color: #aab5c5; border-radius: 999px; padding: .3rem .65rem; font-size: .73rem; font-weight: 700; letter-spacing: .04em; }
    .status-running { color: #ffd27b; border-color: #6f5930; background: #261e11; }
    .status-completed { color: var(--accent); border-color: #2a5c4b; background: #11251e; }
    .status-failed { color: #ff9a9a; border-color: #713e43; background: #28171b; }
    .section-note { color: var(--muted); font-size: .92rem; }
    div.stButton > button[kind="primary"] { background: var(--accent); color: #08130f; border: 0; font-weight: 700; }
    div.stButton > button[kind="primary"]:hover { background: #b6f6dd; color: #08130f; }
    div[data-testid="stExpander"] { border-color: var(--line); border-radius: 12px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def _stage_card(container, stage, status="pending", output=None):
    key, title, description, number = stage
    status_text = {
        "pending": "UP NEXT",
        "running": "IN PROGRESS",
        "completed": "COMPLETE",
        "failed": "FAILED",
    }[status]
    with container.container():
        with st.container(border=True):
            left, right = st.columns([5, 1])
            with left:
                st.markdown(
                    f'<div class="eyebrow">STAGE {number} &nbsp;·&nbsp; {key.upper()}</div>'
                    f'<div class="stage-title">{title}</div>'
                    f'<div class="stage-desc">{description}</div>',
                    unsafe_allow_html=True,
                )
            with right:
                st.markdown(
                    f'<div style="text-align:right;padding-top:.45rem">'
                    f'<span class="status-pill status-{status}">{status_text}</span></div>',
                    unsafe_allow_html=True,
                )
            if output:
                with st.expander("Inspect stage output", expanded=False):
                    st.text(output)


def _extract_sources(search_results):
    pattern = r"Title:\s*(.*?)\s*\nURL:\s*(https?://[^\s]+)"
    return re.findall(pattern, search_results or "")


def _select_latest_run():
    st.session_state["history_selector"] = 0


def _render_results(run):
    result = run["result"]
    search_results = result.get("search_results", "")
    scraped_content = result.get("scraped_content", "")
    report = result.get("report", "")
    feedback = result.get("feedback", "")
    sources = _extract_sources(search_results)
    score = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", feedback, re.IGNORECASE)

    st.markdown("---")
    st.markdown('<div class="eyebrow">RESEARCH COMPLETE</div>', unsafe_allow_html=True)
    st.subheader(run["topic"])
    metrics = st.columns(3)
    metrics[0].metric("Sources discovered", len(sources))
    metrics[1].metric("Pages analyzed", 1 if scraped_content else 0)
    metrics[2].metric("Critic score", f"{score.group(1)}/10" if score else "Reviewed")

    report_column, review_column = st.columns([1.45, 1], gap="large")
    with report_column:
        st.markdown("### Final research report")
        if report:
            st.markdown(report)
            st.download_button(
                "Download report",
                data=report,
                file_name="research-report.md",
                mime="text/markdown",
                type="primary",
            )
        else:
            st.info("The report stage did not return content.")
    with review_column:
        st.markdown("### Critic review")
        if feedback:
            st.markdown(feedback)
        else:
            st.info("The critic stage did not return feedback.")

    if sources:
        st.markdown("### Sources")
        source_columns = st.columns(min(len(sources), 2))
        for index, (title, url) in enumerate(sources):
            with source_columns[index % len(source_columns)]:
                st.link_button(title.strip() or url, url, use_container_width=True)

    with st.expander("Explore the research trail"):
        trail_tabs = st.tabs(["Search results", "Page notes", "Run data"])
        with trail_tabs[0]:
            st.text(search_results or "No search output.")
        with trail_tabs[1]:
            st.text(scraped_content or "No page content.")
        with trail_tabs[2]:
            st.json({"topic": run["topic"], "completed_at": run["completed_at"], **result})
            st.download_button(
                "Download full research data",
                data=json.dumps(
                    {"topic": run["topic"], "completed_at": run["completed_at"], **result},
                    indent=2,
                ),
                file_name="research-data.json",
                mime="application/json",
            )


with st.sidebar:
    st.markdown("## ✳ Research Studio")
    st.caption("A multi-agent research workspace")
    st.markdown("---")
    st.markdown('<div class="eyebrow">WORKFLOW</div>', unsafe_allow_html=True)
    for _, title, _, number in STAGES:
        st.markdown(f"**{number}** &nbsp; {title}", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown('<div class="eyebrow">CONNECTIONS</div>', unsafe_allow_html=True)
    google_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    missing_keys = [key for key in REQUIRED_KEYS if not os.getenv(key)]
    if not google_api_key:
        missing_keys.append("GOOGLE_API_KEY")
    connections = [
        ("TAVILY_API_KEY", "Tavily · web search", os.getenv("TAVILY_API_KEY")),
        ("OPENROUTER_API_KEY", "OpenRouter · search agent", os.getenv("OPENROUTER_API_KEY")),
        ("GOOGLE_API_KEY", "Google · reader & writer", google_api_key),
    ]
    for _, label, value in connections:
        st.markdown(f"{'🟢' if value else '⚪'} {label}")
    if missing_keys:
        st.caption("Add missing keys to your `.env` file to run a research session.")
    st.markdown("---")
    st.caption("Recent sessions")
    history = st.session_state.get("research_history", [])
    if not history:
        st.caption("Your completed runs will appear here.")
    else:
        selected_run = st.selectbox(
            "Open a previous run",
            options=range(len(history)),
            format_func=lambda index: history[index]["topic"],
            label_visibility="collapsed",
            key="history_selector",
        )
        st.session_state["selected_run"] = selected_run

st.markdown('<div class="hero-kicker">Multi-agent intelligence, made visible</div>', unsafe_allow_html=True)
st.title("Research, from question to insight.")
st.markdown(
    '<div class="hero-copy">Follow the whole journey: discover reliable sources, read beyond the headlines, '
    'synthesize the evidence, and get an independent critique.</div>',
    unsafe_allow_html=True,
)
st.write("")

with st.container(border=True):
    st.markdown('<div class="eyebrow">START A RESEARCH SESSION</div>', unsafe_allow_html=True)
    with st.form("research_form"):
        topic = st.text_area(
            "What would you like to understand?",
            placeholder="e.g. How is solid-state battery technology progressing, and what challenges remain?",
            height=100,
            label_visibility="collapsed",
        )
        submit_column, hint_column = st.columns([1, 3], vertical_alignment="center")
        with submit_column:
            run_clicked = st.form_submit_button(
                "Run research  →",
                type="primary",
                use_container_width=True,
                disabled=bool(missing_keys),
                on_click=_select_latest_run,
            )
        with hint_column:
            st.caption("Usually takes a few minutes · uses web search and AI agents")

if run_clicked:
    if not topic.strip():
        st.warning("Enter a research question to begin.")
    else:
        st.markdown("### Following your research")
        st.caption("Each card updates as its agent starts and completes.")
        progress_bar = st.progress(0, text="Preparing the research workflow")
        stage_slots = [st.empty() for _ in STAGES]
        stage_status = {stage[0]: "pending" for stage in STAGES}
        for slot, stage in zip(stage_slots, STAGES):
            _stage_card(slot, stage)

        def update_stage(stage_key, status, output):
            stage_status[stage_key] = status
            stage_index = next(i for i, stage in enumerate(STAGES) if stage[0] == stage_key)
            _stage_card(stage_slots[stage_index], STAGES[stage_index], status, output)
            completed = sum(value == "completed" for value in stage_status.values())
            progress_bar.progress(
                completed / len(STAGES),
                text=f"{completed} of {len(STAGES)} stages complete",
            )

        try:
            result = run_research_pipeline(topic.strip(), progress_callback=update_stage)
        except Exception as exc:
            st.error(f"Research stopped before completion: {exc}")
        else:
            run = {
                "topic": topic.strip(),
                "completed_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "result": result,
            }
            history = st.session_state.get("research_history", [])
            history.insert(0, run)
            st.session_state["research_history"] = history[:5]
            st.session_state["selected_run"] = 0
            st.success("All four stages are complete. Your report is ready below.")
            _render_results(run)
elif st.session_state.get("research_history"):
    selected_index = st.session_state.get("selected_run", 0)
    history = st.session_state["research_history"]
    if selected_index < len(history):
        _render_results(history[selected_index])
else:
    st.markdown("### Your workflow")
    st.markdown(
        '<div class="section-note">Four focused stages work together to turn an open question into a reviewed report.</div>',
        unsafe_allow_html=True,
    )
    for stage in STAGES:
        _stage_card(st.empty(), stage)
