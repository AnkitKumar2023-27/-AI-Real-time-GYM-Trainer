import streamlit as st

THEME_CSS = """
<style>
:root {
    --accent: #22d3ee;
    --accent-2: #a78bfa;
    --accent-3: #f472b6;
    --text: #e5e7eb;
    --text-strong: #ffffff;
    --muted: #94a3b8;
    --card: rgba(255, 255, 255, 0.05);
    --card-strong: rgba(255, 255, 255, 0.09);
    --line: rgba(255, 255, 255, 0.10);
}

/* ---------- Background ---------- */
.stApp {
    background:
        radial-gradient(circle at 10% 0%, rgba(34, 211, 238, 0.16), transparent 40%),
        radial-gradient(circle at 95% 100%, rgba(167, 139, 250, 0.20), transparent 45%),
        linear-gradient(160deg, #070b16 0%, #0b1020 55%, #12102b 100%);
    background-attachment: fixed;
    color: var(--text);
}
header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }
.block-container { max-width: 1280px; padding-top: 2.5rem; padding-bottom: 4rem; }

/* ---------- Headings ---------- */
.stApp h1 {
    font-weight: 800 !important;
    letter-spacing: -0.5px;
    background: linear-gradient(90deg, var(--accent), var(--accent-2), var(--accent-3));
    -webkit-background-clip: text; background-clip: text;
    -webkit-text-fill-color: transparent;
}
.stApp h2, .stApp h3 { color: var(--text-strong); font-weight: 700; }
.stApp h4 { color: var(--muted) !important; font-weight: 400 !important; font-size: 1.05rem !important; }

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: rgba(8, 12, 24, 0.85);
    backdrop-filter: blur(18px);
    border-right: 1px solid var(--line);
}
section[data-testid="stSidebar"] h1 { font-size: 1.5rem !important; }

/* ---------- Dividers ---------- */
.stApp hr {
    border: none !important; height: 1px !important;
    background: linear-gradient(90deg, transparent, var(--line), transparent) !important;
    margin: 1.2rem 0 !important;
}

/* ---------- Inputs ---------- */
.stApp label p { color: var(--text) !important; font-weight: 600; font-size: 0.9rem; }
div[data-baseweb="select"] > div,
div[data-testid="stNumberInputContainer"] {
    background: rgba(8, 12, 24, 0.75) !important;
    border-radius: 12px !important;
    border-color: var(--line) !important;
}
div[data-baseweb="select"] > div:focus-within,
div[data-testid="stNumberInputContainer"]:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(34, 211, 238, 0.25) !important;
}
div[data-testid="stNumberInput"] input { background: transparent !important; color: var(--text-strong) !important; }

/* ---------- Buttons ---------- */
.stButton > button {
    background: linear-gradient(90deg, var(--accent), var(--accent-2));
    color: #04101a; border: none; border-radius: 12px;
    padding: 0.65rem 1rem; font-weight: 700;
    box-shadow: 0 8px 22px rgba(34, 211, 238, 0.28);
    transition: transform .2s ease, box-shadow .2s ease;
}
.stButton > button:hover { color: #04101a; transform: translateY(-2px); box-shadow: 0 12px 30px rgba(167, 139, 250, 0.45); }
.stButton > button:active { transform: translateY(0); }
.st-key-end_session_button button {
    background: transparent; color: var(--accent-3); border: 1.5px solid var(--accent-3); box-shadow: none;
}
.st-key-end_session_button button:hover { background: rgba(244, 114, 182, 0.12); color: #fff; }
.st-key-suggest_button button {
    background: var(--card-strong); color: var(--text-strong); border: 1px solid var(--line); box-shadow: none;
}
.st-key-suggest_button button:hover { border-color: var(--accent); color: var(--accent); }

/* ---------- Metrics ---------- */
div[data-testid="stMetric"] {
    background: var(--card); border: 1px solid var(--line);
    border-top: 3px solid var(--accent); border-radius: 14px; padding: 0.7rem 1rem;
}
div[data-testid="stMetricLabel"] p { color: var(--muted) !important; font-size: 0.8rem; font-weight: 500; }
div[data-testid="stMetricValue"] { color: var(--text-strong); font-weight: 800; font-size: 1.45rem; }

/* ---------- Alerts ---------- */
div[data-testid="stAlert"] { border-radius: 14px; border: 1px solid var(--line); backdrop-filter: blur(10px); }
div[data-testid="stAlert"] p { color: var(--text-strong); }

/* ---------- Cards ---------- */
.card {
    background: var(--card); border: 1px solid var(--line); border-radius: 18px;
    padding: 1.1rem 1.2rem; backdrop-filter: blur(12px);
}
.card h4 { margin: 0 0 .4rem 0; color: var(--text-strong) !important; font-weight: 700 !important; }
.card ul { margin: .3rem 0 0 1.1rem; padding: 0; color: var(--text); line-height: 1.7; }
.chip {
    display: inline-block; padding: 2px 10px; border-radius: 999px; font-size: .75rem; font-weight: 600;
    background: rgba(34, 211, 238, .14); color: var(--accent); border: 1px solid rgba(34, 211, 238, .35);
    margin-bottom: .5rem;
}
.demo-placeholder {
    text-align: center; padding: 2rem 1rem; border-radius: 16px;
    border: 2px dashed rgba(255, 255, 255, .2); color: var(--muted); font-size: .9rem;
}

/* ---------- Hero (empty state) ---------- */
.hero {
    text-align: center; padding: 56px 32px; border-radius: 26px;
    background: linear-gradient(135deg, rgba(34,211,238,.10), rgba(167,139,250,.12));
    border: 1px solid var(--line); box-shadow: 0 24px 60px rgba(0,0,0,.4);
    margin: 18px 0 26px 0;
}
.hero h2 { font-size: 2rem; margin-bottom: .4rem; }
.hero p { color: var(--muted); font-size: 1.05rem; line-height: 1.7; margin: 0; }
.hero strong { color: var(--accent); }

/* ---------- Media ---------- */
.stApp video, .stApp img { border-radius: 16px; }
.stApp video { border: 1px solid var(--line); box-shadow: 0 20px 50px rgba(0,0,0,.5); }

/* ---------- Table ---------- */
div[data-testid="stTable"] {
    background: var(--card); border: 1px solid var(--line); border-radius: 16px;
    padding: .5rem .8rem; overflow-x: auto;
}
div[data-testid="stTable"] table { width: 100%; border-collapse: collapse; color: var(--text); }
div[data-testid="stTable"] thead th {
    background: transparent !important; color: var(--muted) !important; font-size: .82rem; text-align: left;
    border-bottom: 1px solid rgba(255,255,255,.2) !important;
}
div[data-testid="stTable"] tbody td, div[data-testid="stTable"] tbody th {
    background: transparent !important; color: var(--text) !important;
    border-bottom: 1px solid rgba(255,255,255,.07) !important;
}
div[data-testid="stTable"] tbody tr:last-child td, div[data-testid="stTable"] tbody tr:last-child th { border-bottom: none !important; }

/* ---------- Scrollbars ---------- */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,.18); border-radius: 10px; }
::-webkit-scrollbar-thumb:hover { background: rgba(34,211,238,.6); }

@media (max-width: 640px) {
    .block-container { padding-top: 1.5rem; }
    .hero { padding: 32px 16px; }
    div[data-testid="stMetricValue"] { font-size: 1.2rem; }
}
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
"""


def inject_main_styles():
    st.markdown(THEME_CSS, unsafe_allow_html=True)


def card(title, items=None, chip=None):
    """Render a small glass card. `items` becomes a bullet list."""
    chip_html = f'<span class="chip">{chip}</span><br>' if chip else ""
    list_html = ""
    if items:
        list_html = "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
    st.markdown(f'<div class="card">{chip_html}<h4>{title}</h4>{list_html}</div>',
                unsafe_allow_html=True)


def demo_placeholder(slug):
    st.markdown(
        f'<div class="demo-placeholder">🎬 No demo yet<br>'
        f'Add <code>static/demos/{slug}.gif</code> (or .mp4 / .webm)</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Login page + history panel
# ---------------------------------------------------------------------------
LOGIN_CSS = """
<style>
.block-container { max-width: 760px !important; padding-top: 3.5rem !important; }

/* floating glow orbs behind the page */
.stApp::before, .stApp::after {
    content: ""; position: fixed; width: 460px; height: 460px; border-radius: 50%;
    filter: blur(90px); opacity: .35; z-index: 0; pointer-events: none;
}
.stApp::before { background: #22d3ee; top: -140px; left: -120px; animation: floatA 14s ease-in-out infinite alternate; }
.stApp::after  { background: #a78bfa; bottom: -160px; right: -120px; animation: floatB 16s ease-in-out infinite alternate; }
@keyframes floatA { to { transform: translate(120px, 90px); } }
@keyframes floatB { to { transform: translate(-110px, -80px); } }
.block-container, section.main { position: relative; z-index: 1; }

.stApp h1 { text-align: center; font-size: 2.7rem !important; line-height: 1.15; }
.stApp .stMarkdown p { text-align: center; }

/* the sign-in card */
div[data-testid="stForm"] {
    background: rgba(255,255,255,.06);
    border: 1px solid rgba(255,255,255,.14) !important;
    border-radius: 24px;
    padding: 1.8rem 1.8rem 1.4rem;
    backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
    box-shadow: 0 30px 80px rgba(0,0,0,.5), 0 0 60px rgba(167,139,250,.14);
}
div[data-testid="stTextInput"] input {
    background: rgba(8,12,24,.8) !important; color: #fff !important;
    border-radius: 12px !important; padding: .85rem 1rem !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #22d3ee !important; box-shadow: 0 0 0 3px rgba(34,211,238,.25) !important;
}
div[data-testid="stFormSubmitButton"] button, .stApp .stButton > button {
    background: linear-gradient(90deg, #22d3ee, #a78bfa) !important;
    color: #04101a !important; border: none !important; border-radius: 12px !important;
    padding: .8rem 1rem !important; font-weight: 800 !important; letter-spacing: .4px;
    box-shadow: 0 10px 28px rgba(34,211,238,.32) !important;
    transition: transform .2s ease, box-shadow .2s ease;
}
div[data-testid="stFormSubmitButton"] button:hover { transform: translateY(-2px); box-shadow: 0 14px 34px rgba(167,139,250,.5) !important; }

/* feature tiles under the card */
.feat-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 14px; margin-top: 28px; }
.feat { background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.10); border-radius: 18px; padding: 16px 14px; text-align: center; transition: transform .2s ease, border-color .2s ease; }
.feat:hover { transform: translateY(-4px); border-color: rgba(34,211,238,.5); }
.feat .ico { font-size: 1.7rem; }
.feat h5 { margin: .4rem 0 .2rem; color: #fff; font-size: .95rem; }
.feat p { margin: 0; color: #94a3b8; font-size: .8rem; line-height: 1.5; text-align: center !important; }
.login-tag { text-align: center; color: #94a3b8; font-size: .85rem; margin-top: 22px; }

@media (prefers-reduced-motion: reduce) { .stApp::before, .stApp::after { animation: none; } }
</style>
"""


def inject_login_styles():
    st.markdown(LOGIN_CSS, unsafe_allow_html=True)


def login_features():
    tiles = [
        ("📷", "Live pose tracking", "AI watches your form through the webcam"),
        ("🎙️", "Voice coach", "Spoken tips and next-exercise suggestions"),
        ("🎬", "Exercise demos", "See the right form before you start"),
        ("📊", "Progress history", "Reps, sets and time saved for you"),
    ]
    html = '<div class="feat-grid">' + "".join(
        f'<div class="feat"><div class="ico">{i}</div><h5>{t}</h5><p>{d}</p></div>'
        for i, t, d in tiles
    ) + '</div><div class="login-tag">8 exercises • no equipment needed to start</div>'
    st.markdown(html, unsafe_allow_html=True)


HISTORY_CSS = """
<style>
.hist-item { background: rgba(255,255,255,.05); border: 1px solid rgba(255,255,255,.10);
    border-left: 3px solid #22d3ee; border-radius: 14px; padding: 10px 12px; margin-bottom: 10px; }
.hist-top { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; }
.hist-name { color: #fff; font-weight: 700; font-size: .92rem; }
.hist-date { color: #94a3b8; font-size: .75rem; white-space: nowrap; }
.hist-stats { display: flex; gap: 8px; margin-top: 6px; flex-wrap: wrap; }
.hist-stats span { background: rgba(34,211,238,.12); color: #67e8f9; border-radius: 999px;
    padding: 2px 9px; font-size: .75rem; font-weight: 600; }
</style>
"""


def _fmt_time(seconds):
    seconds = int(round(float(seconds or 0)))
    m, s = divmod(seconds, 60)
    return f"{m}m {s}s" if m else f"{s}s"


def history_cards_html(rows):
    """rows: list of dicts with Exercise, Date, Reps, Sets, Time (sec)."""
    if not rows:
        return ""
    items = "".join(
        f'<div class="hist-item"><div class="hist-top">'
        f'<span class="hist-name">{r["Exercise"]}</span><span class="hist-date">{r["Date"]}</span></div>'
        f'<div class="hist-stats"><span>{int(r["Reps"])} reps</span><span>{int(r["Sets"])} sets</span>'
        f'<span>{_fmt_time(r["Time (sec)"])}</span></div></div>'
        for r in rows
    )
    return HISTORY_CSS + items
