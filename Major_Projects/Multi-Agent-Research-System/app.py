import streamlit as st
import time
import os
import re
from dotenv import load_dotenv

load_dotenv()

# ─────────────────────────────────────────────────────────────────────────────
# Page config
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Research System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# CSS — dark glassmorphism + expander styling
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
:root {
    --bg: #0d0f1a;
    --surface: rgba(255,255,255,0.05);
    --border: rgba(255,255,255,0.10);
    --accent: #7c6df0;
    --accent2: #5de6c8;
    --text: #e2e8f0;
    --muted: #8892a4;
    --success: #22c55e;
    --warning: #f59e0b;
    --danger: #ef4444;
}

.stApp { background: var(--bg); color: var(--text); }
section[data-testid="stSidebar"] {
    background: rgba(13,15,26,0.97);
    border-right: 1px solid var(--border);
}
#MainMenu, footer, header { visibility: hidden; }

/* ── Brand header ── */
.brand-header {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 28px 36px;
    margin-bottom: 24px;
    position: relative; overflow: hidden;
}
.brand-header::before {
    content: '';
    position: absolute; top: -50%; left: -50%;
    width: 200%; height: 200%;
    background:
        radial-gradient(circle at 30% 50%, rgba(124,109,240,0.15) 0%, transparent 60%),
        radial-gradient(circle at 70% 50%, rgba(93,230,200,0.10) 0%, transparent 60%);
    pointer-events: none;
}
.brand-title {
    font-size: 2.2rem; font-weight: 800;
    background: linear-gradient(90deg, #7c6df0, #5de6c8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin: 0 0 4px 0;
}
.brand-sub { color: var(--muted); font-size: 0.95rem; margin: 0; }

/* ── Stepper ── */
.stepper {
    display: flex; justify-content: space-between; align-items: center;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 18px 24px;
    margin-bottom: 20px;
}
.step {
    display: flex; flex-direction: column; align-items: center;
    flex: 1; position: relative;
}
.step:not(:last-child)::after {
    content: '';
    position: absolute; top: 20px; left: 55%;
    width: 90%; height: 2px;
    background: var(--border);
}
.step.done:not(:last-child)::after   { background: var(--accent2); }
.step.active:not(:last-child)::after {
    background: linear-gradient(90deg, var(--accent2) 0%, var(--border) 100%);
}
.step-icon {
    width: 40px; height: 40px; border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    border: 2px solid var(--border);
    background: rgba(255,255,255,0.03);
    margin-bottom: 7px; z-index: 1;
}
.step.done   .step-icon { background: rgba(93,230,200,0.15);  border-color: var(--accent2); }
.step.active .step-icon {
    background: rgba(124,109,240,0.2);
    border-color: var(--accent);
    box-shadow: 0 0 14px rgba(124,109,240,0.45);
}
.step-label { font-size: 0.70rem; color: var(--muted); text-align: center; }
.step.done   .step-label { color: var(--accent2); }
.step.active .step-label { color: var(--text); font-weight: 600; }

/* ── Metric cards ── */
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 20px;
    text-align: center;
}
.metric-value {
    font-size: 1.9rem; font-weight: 800;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.metric-label {
    font-size: 0.72rem; color: var(--muted);
    margin-top: 4px; text-transform: uppercase; letter-spacing: 0.06em;
}

/* ── Step toggle cards (expanders) ── */
div[data-testid="stExpander"] {
    border-radius: 12px !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    margin-bottom: 12px !important;
    overflow: hidden;
}
div[data-testid="stExpander"]:has(.search-card)   { border-color: rgba(93,230,200,0.30) !important; }
div[data-testid="stExpander"]:has(.reader-card)   { border-color: rgba(124,109,240,0.30) !important; }
div[data-testid="stExpander"]:has(.writer-card)   { border-color: rgba(245,158,11,0.30)  !important; }
div[data-testid="stExpander"]:has(.critic-card)   { border-color: rgba(239,68,68,0.25)   !important; }

div[data-testid="stExpanderToggleIcon"] { color: var(--accent2) !important; }
details summary {
    padding: 14px 18px !important;
    font-weight: 600 !important;
    color: var(--text) !important;
    cursor: pointer !important;
    list-style: none;
}
details summary::-webkit-details-marker { display: none; }
details[open] summary {
    border-bottom: 1px solid var(--border);
}
details > div {
    padding: 20px 22px !important;
}

/* ── Terminal log box ── */
.log-box {
    background: #080a12;
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px;
    padding: 14px 18px;
    font-family: 'Courier New', monospace;
    font-size: 0.77rem;
    color: #64ffda;
    max-height: 340px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-all;
    line-height: 1.6;
}

/* ── Report body ── */
.report-body {
    font-size: 0.93rem;
    line-height: 1.85;
    color: var(--text);
}
.report-body h1, .report-body h2, .report-body h3 {
    color: #c4b5fd; margin-top: 1.2em;
}

/* ── Critic card inner ── */
.score-pill {
    display: inline-block;
    background: linear-gradient(135deg, var(--accent), var(--accent2));
    color: #fff; font-size: 1.4rem; font-weight: 800;
    border-radius: 50px; padding: 5px 22px;
    margin-bottom: 14px;
}
.tag {
    display: inline-block;
    background: rgba(93,230,200,0.12);
    border: 1px solid rgba(93,230,200,0.3);
    color: var(--accent2);
    font-size: 0.74rem; border-radius: 6px; padding: 3px 10px;
    margin: 3px 2px;
}
.tag-warn {
    background: rgba(245,158,11,0.12);
    border-color: rgba(245,158,11,0.3);
    color: var(--warning);
}
.verdict-banner {
    background: linear-gradient(135deg, rgba(124,109,240,0.12), rgba(93,230,200,0.08));
    border: 1px solid rgba(93,230,200,0.22);
    border-radius: 10px; padding: 12px 18px;
    font-style: italic; color: var(--accent2);
    font-size: 0.92rem; margin-top: 14px;
}

/* ── Buttons ── */
div.stButton > button {
    background: linear-gradient(135deg, var(--accent) 0%, #9d8ef5 100%);
    color: #fff; border: none; border-radius: 10px;
    padding: 11px 28px; font-size: 0.95rem; font-weight: 600;
    cursor: pointer; width: 100%;
    transition: all 0.2s;
}
div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(124,109,240,0.4);
}
div.stDownloadButton > button {
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text); border-radius: 8px;
    padding: 7px 18px; font-size: 0.82rem; width: 100%;
}
div.stDownloadButton > button:hover {
    border-color: var(--accent2); color: var(--accent2);
}

/* ── Input ── */
div[data-baseweb="input"] input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
}
div[data-baseweb="input"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(124,109,240,0.2) !important;
}

/* ── Progress bar ── */
div[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, var(--accent), var(--accent2)) !important;
}

/* ── Sidebar ── */
.sidebar-logo { font-size: 1.25rem; font-weight: 700; color: var(--accent); margin-bottom: 2px; }
.sidebar-ver  { font-size: 0.70rem; color: var(--muted); margin-bottom: 18px; }
.env-badge {
    display: inline-block; border-radius: 6px; padding: 2px 9px;
    font-size: 0.70rem; font-weight: 600;
}
.env-ok   { background: rgba(34,197,94,0.14);  color: #22c55e; border: 1px solid rgba(34,197,94,0.28); }
.env-fail { background: rgba(239,68,68,0.14);  color: #ef4444; border: 1px solid rgba(239,68,68,0.28); }

/* ── Step card header label ── */
.card-label {
    display: flex; align-items: center; gap: 10px; font-size: 0.95rem;
}
.card-badge {
    font-size: 0.68rem; font-weight: 700; border-radius: 20px;
    padding: 2px 10px; letter-spacing: 0.04em;
}
.badge-search { background: rgba(93,230,200,0.15); color: var(--accent2); border: 1px solid rgba(93,230,200,0.3); }
.badge-reader { background: rgba(124,109,240,0.15); color: #c4b5fd;        border: 1px solid rgba(124,109,240,0.3); }
.badge-writer { background: rgba(245,158,11,0.15);  color: var(--warning); border: 1px solid rgba(245,158,11,0.3); }
.badge-critic { background: rgba(239,68,68,0.15);   color: #f87171;        border: 1px solid rgba(239,68,68,0.3); }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Session state
# ─────────────────────────────────────────────────────────────────────────────
for k, v in {
    "result": None,
    "running": False,
    "elapsed": 0.0,
    "history": [],
    "prefill": "",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────
STEPS = [
    ("🔍", "Search Agent"),
    ("📖", "Reader Agent"),
    ("✍️",  "Writer Chain"),
    ("🧐", "Critic Review"),
]

def stepper_html(active: int, done: bool = False) -> str:
    h = '<div class="stepper">'
    for i, (icon, label) in enumerate(STEPS):
        cls = "step done" if (done or i < active) else ("step active" if i == active else "step")
        h += (f'<div class="{cls}">'
              f'<div class="step-icon">{icon}</div>'
              f'<div class="step-label">{label}</div>'
              f'</div>')
    return h + "</div>"


def parse_critic(text: str):
    score, strengths, improvements, verdict = None, [], [], ""
    m = re.search(r"Score:\s*(\d+(?:\.\d+)?)\s*/\s*10", text, re.I)
    if m: score = m.group(1)
    mode = None
    for line in text.splitlines():
        s = line.strip()
        if re.match(r"Strengths?:", s, re.I):        mode = "s"; continue
        if re.match(r"Areas? to Improve:", s, re.I): mode = "i"; continue
        if re.match(r"One.line verdict:", s, re.I):
            mode = None
            verdict = re.sub(r"One.line verdict:\s*", "", s, flags=re.I).strip('"').strip()
            continue
        if mode == "s" and s.startswith("-"): strengths.append(s[1:].strip())
        if mode == "i" and s.startswith("-"): improvements.append(s[1:].strip())
    return score, strengths, improvements, verdict


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">🧠 ResearchAI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-ver">v1.0 · Multi-Agent Pipeline</div>', unsafe_allow_html=True)
    st.divider()

    st.markdown("**🔑 API Key Status**")
    for name, val in {
        "Tavily":     os.getenv("TAVILY_API_KEY"),
        "OpenRouter": os.getenv("OPENROUTER_API_KEY"),
        "Google":     os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"),
    }.items():
        cls = "env-ok" if val else "env-fail"
        txt = "✓ Set" if val else "✗ Missing"
        st.markdown(
            f"<div style='display:flex;justify-content:space-between;align-items:center;"
            f"margin-bottom:6px'><span style='font-size:0.82rem;color:#8892a4'>{name}</span>"
            f"<span class='env-badge {cls}'>{txt}</span></div>",
            unsafe_allow_html=True,
        )

    st.divider()
    st.markdown("**⚙️ Pipeline**")
    st.markdown(
        "<div style='font-size:0.8rem;color:#8892a4'>🔍 Search Agent → 📖 Reader Agent<br>"
        "→ ✍️ Writer Chain → 🧐 Critic Chain</div>",
        unsafe_allow_html=True,
    )

    if st.session_state.history:
        st.divider()
        st.markdown("**🕒 Recent Topics**")
        for i, h in enumerate(reversed(st.session_state.history[-5:])):
            label = h[:34] + ("…" if len(h) > 34 else "")
            if st.button(f"↩ {label}", key=f"hist_{i}"):
                st.session_state.prefill = h
                st.rerun()

    st.divider()
    st.caption("LangChain · LangGraph · Gemini · Tavily · Streamlit")


# ─────────────────────────────────────────────────────────────────────────────
# Brand header
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="brand-header">
  <p class="brand-title">🧠 Multi-Agent Research System</p>
  <p class="brand-sub">AI-powered pipeline &nbsp;·&nbsp; Search → Scrape → Write → Critique</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Input row
# ─────────────────────────────────────────────────────────────────────────────
prefill = st.session_state.pop("prefill", "") if "prefill" in st.session_state else ""
topic = st.text_input(
    "🔎 Research topic",
    value=prefill,
    placeholder="e.g.  Quantum computing in drug discovery",
)
col_btn, col_time = st.columns([3, 1])
with col_btn:
    run_btn = st.button("🚀 Run Research Pipeline", disabled=st.session_state.running)
with col_time:
    timer_slot = st.empty()

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# Live pipeline area — placeholders declared ONCE so order is fixed
# ─────────────────────────────────────────────────────────────────────────────
stepper_slot  = st.empty()
progress_slot = st.empty()
status_slot   = st.empty()
st.markdown("<br>", unsafe_allow_html=True)

# Four toggle-card slots, one per step
card_slots = [st.empty(), st.empty(), st.empty(), st.empty()]

# Final metrics + summary slot (after all steps done)
summary_slot = st.empty()


# ─────────────────────────────────────────────────────────────────────────────
# Pipeline runner
# ─────────────────────────────────────────────────────────────────────────────
def run_pipeline(topic: str):
    from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain

    state = {}
    t0 = time.time()

    # ── Step 0: Search ──────────────────────────────────────────────────────
    stepper_slot.markdown(stepper_html(0), unsafe_allow_html=True)
    progress_slot.progress(0.05)
    status_slot.info("🔍 Search Agent is scouring the web…")

    sa = build_search_agent()
    sr = sa.invoke({"messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]})
    state["search_results"] = sr["messages"][-1].content

    # Card 0 — Search results (open by default)
    with card_slots[0].expander("🔍 Search Agent  —  click to expand / collapse", expanded=True):
        st.markdown(
            "<div class='card-label'>"
            "<span class='card-badge badge-search'>SEARCH RESULTS</span>"
            "</div><br>",
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="log-box search-card">{state["search_results"]}</div>',
                    unsafe_allow_html=True)

    # ── Step 1: Reader ──────────────────────────────────────────────────────
    stepper_slot.markdown(stepper_html(1), unsafe_allow_html=True)
    progress_slot.progress(0.30)
    status_slot.info("📖 Reader Agent is scraping the top source…")

    ra = build_reader_agent()
    rr = ra.invoke({"messages": [("user",
        f"Based on the following search result about '{topic}', "
        f"pick the most relevant URL and scrape it for deeper content.\n\n"
        f"Search Results:\n{state['search_results'][:800]}")]})
    state["scraped_content"] = rr["messages"][-1].content

    # Card 1 — Scraped content
    with card_slots[1].expander("📖 Reader Agent  —  click to expand / collapse", expanded=True):
        st.markdown(
            "<div class='card-label'>"
            "<span class='card-badge badge-reader'>SCRAPED CONTENT</span>"
            "</div><br>",
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="log-box reader-card">{state["scraped_content"]}</div>',
                    unsafe_allow_html=True)

    # ── Step 2: Writer ──────────────────────────────────────────────────────
    stepper_slot.markdown(stepper_html(2), unsafe_allow_html=True)
    progress_slot.progress(0.58)
    status_slot.info("✍️ Writer is drafting the research report…")

    combined = (
        f"SEARCH_RESULTS:\n{state['search_results']}\n\n"
        f"DETAILED_SCRAPED_CONTENT:\n{state['scraped_content']}"
    )
    state["report"] = writer_chain.invoke({"topic": topic, "research": combined})

    # Card 2 — Report
    with card_slots[2].expander("✍️ Writer Chain  —  click to expand / collapse", expanded=True):
        st.markdown(
            "<div class='card-label'>"
            "<span class='card-badge badge-writer'>DRAFT REPORT</span>"
            "</div><br>",
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="report-body">{state["report"]}</div>',
                    unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        dl1, dl2, _ = st.columns([1, 1, 2])
        with dl1:
            st.download_button("⬇️ Download .md", data=state["report"],
                               file_name="report.md", mime="text/markdown")
        with dl2:
            html_out = (f"<html><body style='font-family:sans-serif;max-width:800px;"
                        f"margin:auto;padding:40px'>{state['report']}</body></html>")
            st.download_button("⬇️ Download .html", data=html_out,
                               file_name="report.html", mime="text/html")

    # ── Step 3: Critic ──────────────────────────────────────────────────────
    stepper_slot.markdown(stepper_html(3), unsafe_allow_html=True)
    progress_slot.progress(0.82)
    status_slot.info("🧐 Critic is reviewing the report…")

    state["feedback"] = critic_chain.invoke({"report": state["report"]})
    score, strengths, improvements, verdict = parse_critic(state["feedback"])

    # Card 3 — Critic scorecard
    with card_slots[3].expander("🧐 Critic Review  —  click to expand / collapse", expanded=True):
        st.markdown(
            "<div class='card-label'>"
            "<span class='card-badge badge-critic'>CRITIC SCORECARD</span>"
            "</div><br>",
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="score-pill">Score: {score or "?"}/10</div>',
                    unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**✅ Strengths**")
            if strengths:
                st.markdown("".join(f'<span class="tag">{s}</span>' for s in strengths),
                            unsafe_allow_html=True)
            else:
                st.caption("(See full response below)")
        with c2:
            st.markdown("**⚠️ Areas to Improve**")
            if improvements:
                st.markdown("".join(f'<span class="tag tag-warn">{s}</span>' for s in improvements),
                            unsafe_allow_html=True)
            else:
                st.caption("(See full response below)")

        if verdict:
            st.markdown(f'<div class="verdict-banner">💬 &ldquo;{verdict}&rdquo;</div>',
                        unsafe_allow_html=True)

        with st.expander("🗒 Full critic response"):
            st.markdown(f'<div class="log-box critic-card">{state["feedback"]}</div>',
                        unsafe_allow_html=True)

    # ── Done ────────────────────────────────────────────────────────────────
    elapsed = time.time() - t0
    stepper_slot.markdown(stepper_html(0, done=True), unsafe_allow_html=True)
    progress_slot.progress(1.0)
    status_slot.success(f"✅ Research complete in **{elapsed:.1f}s**")
    timer_slot.metric("⏱", f"{elapsed:.1f}s")

    # Summary metric row
    wc = len(state["report"].split())
    uc = len(set(re.findall(r"https?://\S+", state["search_results"])))
    with summary_slot.container():
        st.markdown("---")
        m1, m2, m3, m4 = st.columns(4)
        for col, val, label in [
            (m1, f"{score or '—'}/10", "Critic Score"),
            (m2, f"{wc:,}", "Report Words"),
            (m3, str(uc), "Sources Found"),
            (m4, f"{elapsed:.1f}s", "Time Elapsed"),
        ]:
            with col:
                st.markdown(
                    f'<div class="metric-card">'
                    f'<div class="metric-value">{val}</div>'
                    f'<div class="metric-label">{label}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    return state, elapsed


# ─────────────────────────────────────────────────────────────────────────────
# Trigger
# ─────────────────────────────────────────────────────────────────────────────
if run_btn and topic.strip():
    st.session_state.running = True
    st.session_state.result  = None
    summary_slot.empty()
    for s in card_slots:
        s.empty()

    try:
        result, elapsed = run_pipeline(topic)
        st.session_state.result  = result
        st.session_state.elapsed = elapsed
        if topic not in st.session_state.history:
            st.session_state.history.append(topic)
    except Exception as e:
        stepper_slot.empty()
        progress_slot.empty()
        status_slot.error(f"❌ Pipeline error: {e}")
    finally:
        st.session_state.running = False

elif run_btn:
    st.warning("⚠️ Please enter a research topic first.")


# ─────────────────────────────────────────────────────────────────────────────
# Empty / idle state
# ─────────────────────────────────────────────────────────────────────────────
elif not st.session_state.running and not st.session_state.result:
    stepper_slot.markdown(stepper_html(0, done=False), unsafe_allow_html=True)
    card_slots[0].markdown("""
    <div style="text-align:center;padding:52px 20px;">
      <div style="font-size:3.6rem">🧠</div>
      <h3 style="color:#8892a4;margin-top:10px">Ready to Research</h3>
      <p style="color:#555f70;font-size:0.9rem">
        Enter a topic above and hit <strong style="color:#7c6df0">Run Research Pipeline</strong>.<br>
        Each agent's output will appear as a toggle card you can open and close.
      </p>
      <div style="display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin-top:18px">
        <span class="tag">Quantum computing</span>
        <span class="tag">AI in healthcare</span>
        <span class="tag">Climate tech</span>
        <span class="tag">Web3 future</span>
        <span class="tag">Space exploration 2025</span>
      </div>
    </div>
    """, unsafe_allow_html=True)
