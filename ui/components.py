"""
ui/components.py — Premium luxury-tech UI for Resume Intelligence System
Design: Deep navy editorial × warm amber accents × IBM Plex Mono data typography
"""
import streamlit as st


def inject_global_css():
    st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:ital,wght@0,300;0,400;0,500;0,600;1,400&family=IBM+Plex+Sans:wght@300;400;500;600;700&family=Playfair+Display:ital,wght@0,700;0,900;1,700&display=swap');

/* ═══════════════════════════════════════
   CSS VARIABLES
═══════════════════════════════════════ */
:root {
  --bg-base:      #06080F;
  --bg-surface:   #0C1018;
  --bg-elevated:  #111722;
  --bg-overlay:   #161E2E;
  --border-subtle: rgba(255,255,255,0.06);
  --border-mid:    rgba(255,255,255,0.11);
  --border-bright: rgba(255,255,255,0.18);
  --gold:         #F5C842;
  --gold-dim:     #C49A28;
  --gold-glow:    rgba(245,200,66,0.15);
  --gold-bg:      rgba(245,200,66,0.08);
  --teal:         #2DD4BF;
  --teal-dim:     rgba(45,212,191,0.6);
  --teal-glow:    rgba(45,212,191,0.12);
  --rose:         #FB7185;
  --rose-bg:      rgba(251,113,133,0.08);
  --amber:        #FB923C;
  --amber-bg:     rgba(251,146,60,0.08);
  --text-primary:   #F0F4FF;
  --text-secondary: #8B95A8;
  --text-muted:     #3D4A5C;
  --text-dim:       #1E2A3A;
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 16px;
  --radius-xl: 22px;
}

/* ═══════════════════════════════════════
   BASE & BACKGROUND
═══════════════════════════════════════ */
html, body { background: var(--bg-base) !important; }

/* Noise texture + radial glow */
.stApp {
  background: var(--bg-base) !important;
  background-image:
    radial-gradient(ellipse 80% 50% at 20% -10%, rgba(245,200,66,0.06) 0%, transparent 60%),
    radial-gradient(ellipse 60% 40% at 80% 100%, rgba(45,212,191,0.04) 0%, transparent 50%),
    url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.025'/%3E%3C/svg%3E") !important;
  background-attachment: fixed !important;
}

/* ═══════════════════════════════════════
   SIDEBAR
═══════════════════════════════════════ */
section[data-testid="stSidebar"] {
  background: var(--bg-surface) !important;
  border-right: 1px solid var(--border-subtle) !important;
  box-shadow: 4px 0 40px rgba(0,0,0,0.4) !important;
}
section[data-testid="stSidebar"] > div { padding: 0 !important; }

/* Nav radio */
section[data-testid="stSidebar"] .stRadio > div {
  gap: 2px !important;
}
section[data-testid="stSidebar"] .stRadio label {
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11.5px !important;
  color: var(--text-muted) !important;
  padding: 8px 12px !important;
  border-radius: var(--radius-sm) !important;
  transition: all 0.15s ease !important;
  cursor: pointer !important;
  letter-spacing: 0.03em !important;
}
section[data-testid="stSidebar"] .stRadio label:hover {
  color: var(--text-secondary) !important;
  background: rgba(255,255,255,0.04) !important;
}
section[data-testid="stSidebar"] .stRadio [aria-checked="true"] + label,
section[data-testid="stSidebar"] .stRadio label[data-checked="true"] {
  color: var(--gold) !important;
  background: var(--gold-bg) !important;
}

/* ═══════════════════════════════════════
   HIDE STREAMLIT CHROME
═══════════════════════════════════════ */
#MainMenu, footer, header, .stDeployButton { display: none !important; }

/* ═══════════════════════════════════════
   TYPOGRAPHY BASE
═══════════════════════════════════════ */
html, body, [class*="css"] {
  font-family: 'IBM Plex Sans', sans-serif !important;
  color: var(--text-primary) !important;
}
p, li, span { color: var(--text-secondary) !important; }

/* ═══════════════════════════════════════
   INPUTS & FORM ELEMENTS
═══════════════════════════════════════ */
.stTextArea textarea,
.stTextInput input,
div[data-baseweb="input"] input {
  background: var(--bg-elevated) !important;
  border: 1px solid var(--border-mid) !important;
  border-radius: var(--radius-md) !important;
  color: var(--text-primary) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12.5px !important;
  caret-color: var(--gold) !important;
  transition: border-color 0.2s, box-shadow 0.2s !important;
  box-shadow: 0 1px 3px rgba(0,0,0,0.3) inset !important;
}
.stTextArea textarea:focus,
.stTextInput input:focus {
  border-color: rgba(245,200,66,0.45) !important;
  box-shadow: 0 0 0 3px rgba(245,200,66,0.06), 0 1px 3px rgba(0,0,0,0.3) inset !important;
  outline: none !important;
}

/* Selectbox */
div[data-baseweb="select"] > div {
  background: var(--bg-elevated) !important;
  border: 1px solid var(--border-mid) !important;
  border-radius: var(--radius-md) !important;
  color: var(--text-primary) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12px !important;
}
div[data-baseweb="popover"] { background: var(--bg-overlay) !important; border: 1px solid var(--border-mid) !important; border-radius: var(--radius-md) !important; }
div[data-baseweb="menu"] { background: var(--bg-overlay) !important; }
div[data-baseweb="option"] { background: transparent !important; color: var(--text-secondary) !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 12px !important; }
div[data-baseweb="option"]:hover { background: rgba(255,255,255,0.06) !important; color: var(--text-primary) !important; }

/* File uploader */
section[data-testid="stFileUploaderDropzone"] {
  background: var(--bg-elevated) !important;
  border: 1.5px dashed rgba(245,200,66,0.2) !important;
  border-radius: var(--radius-lg) !important;
  transition: all 0.25s ease !important;
}
section[data-testid="stFileUploaderDropzone"]:hover {
  border-color: rgba(245,200,66,0.5) !important;
  background: var(--gold-bg) !important;
}
section[data-testid="stFileUploaderDropzone"] span,
section[data-testid="stFileUploaderDropzone"] p {
  color: var(--text-muted) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12px !important;
}

/* Checkbox */
.stCheckbox label p { color: var(--text-secondary) !important; font-size: 13px !important; font-family: 'IBM Plex Sans', sans-serif !important; }
.stCheckbox [data-testid="stCheckbox"] { accent-color: var(--gold) !important; }

/* ═══════════════════════════════════════
   BUTTONS
═══════════════════════════════════════ */
/* Primary */
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #F5C842 0%, #E8A820 100%) !important;
  color: #0A0800 !important;
  border: none !important;
  border-radius: var(--radius-md) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-weight: 600 !important;
  font-size: 13px !important;
  letter-spacing: 0.06em !important;
  text-transform: uppercase !important;
  padding: 0.65rem 1.8rem !important;
  transition: all 0.2s ease !important;
  box-shadow: 0 4px 24px rgba(245,200,66,0.3), 0 1px 3px rgba(0,0,0,0.4) !important;
}
.stButton > button[kind="primary"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 32px rgba(245,200,66,0.45), 0 2px 6px rgba(0,0,0,0.4) !important;
  background: linear-gradient(135deg, #FFD44D 0%, #F5C842 100%) !important;
}
.stButton > button[kind="primary"]:active { transform: translateY(0) !important; }

/* Secondary */
.stButton > button:not([kind="primary"]) {
  background: transparent !important;
  border: 1px solid var(--border-mid) !important;
  border-radius: var(--radius-md) !important;
  color: var(--text-secondary) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11.5px !important;
  letter-spacing: 0.04em !important;
  transition: all 0.18s ease !important;
}
.stButton > button:not([kind="primary"]):hover {
  border-color: var(--border-bright) !important;
  color: var(--text-primary) !important;
  background: rgba(255,255,255,0.04) !important;
}

/* Download button */
.stDownloadButton > button {
  background: rgba(45,212,191,0.08) !important;
  border: 1px solid rgba(45,212,191,0.25) !important;
  color: var(--teal) !important;
  border-radius: var(--radius-md) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 11.5px !important;
  letter-spacing: 0.05em !important;
  transition: all 0.18s ease !important;
}
.stDownloadButton > button:hover {
  background: rgba(45,212,191,0.14) !important;
  border-color: rgba(45,212,191,0.4) !important;
  box-shadow: 0 4px 16px rgba(45,212,191,0.15) !important;
  transform: translateY(-1px) !important;
}

/* ═══════════════════════════════════════
   PROGRESS BAR
═══════════════════════════════════════ */
.stProgress { background: rgba(255,255,255,0.05) !important; border-radius: 99px !important; overflow: hidden !important; }
.stProgress > div > div > div > div {
  background: linear-gradient(90deg, var(--gold-dim) 0%, var(--gold) 50%, var(--teal) 100%) !important;
  border-radius: 99px !important;
  box-shadow: 0 0 12px rgba(245,200,66,0.4) !important;
  transition: width 0.4s ease !important;
}

/* ═══════════════════════════════════════
   ALERTS
═══════════════════════════════════════ */
div[data-testid="stAlert"] {
  border-radius: var(--radius-md) !important;
  border: 1px solid !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12px !important;
}
.stSuccess { background: rgba(45,212,191,0.07) !important; border-color: rgba(45,212,191,0.25) !important; color: var(--teal) !important; }
.stInfo    { background: rgba(245,200,66,0.07) !important; border-color: rgba(245,200,66,0.25) !important; color: var(--gold) !important; }
.stWarning { background: var(--amber-bg) !important; border-color: rgba(251,146,60,0.3) !important; color: var(--amber) !important; }
.stError   { background: var(--rose-bg) !important;  border-color: rgba(251,113,133,0.3) !important;  color: var(--rose) !important; }

/* ═══════════════════════════════════════
   EXPANDER
═══════════════════════════════════════ */
.streamlit-expanderHeader {
  background: var(--bg-elevated) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-md) !important;
  font-family: 'IBM Plex Mono', monospace !important;
  font-size: 12px !important;
  color: var(--text-secondary) !important;
  transition: all 0.15s !important;
}
.streamlit-expanderHeader:hover { border-color: var(--border-mid) !important; color: var(--text-primary) !important; }
.streamlit-expanderContent {
  background: var(--bg-elevated) !important;
  border: 1px solid var(--border-subtle) !important;
  border-top: none !important;
  border-radius: 0 0 var(--radius-md) var(--radius-md) !important;
}

/* ═══════════════════════════════════════
   SLIDER
═══════════════════════════════════════ */
.stSlider [data-baseweb="slider"] [role="slider"] { background: var(--gold) !important; border-color: var(--gold) !important; }
.stSlider [data-baseweb="slider"] div[data-testid="stSliderTrackFill"] { background: var(--gold) !important; }

/* ═══════════════════════════════════════
   COLUMNS
═══════════════════════════════════════ */
div[data-testid="column"] { padding: 0 8px !important; }
div[data-testid="stHorizontalBlock"] { gap: 0 !important; }

/* ═══════════════════════════════════════
   TABLES (markdown)
═══════════════════════════════════════ */
table { width: 100%; border-collapse: collapse; }
th { font-family: 'IBM Plex Mono', monospace !important; font-size: 11px !important; color: var(--text-muted) !important; text-transform: uppercase; letter-spacing: 0.1em; padding: 8px 12px; border-bottom: 1px solid var(--border-subtle); text-align: left; }
td { font-family: 'IBM Plex Mono', monospace !important; font-size: 12px !important; color: var(--text-secondary) !important; padding: 8px 12px; border-bottom: 1px solid var(--border-subtle); }
tr:last-child td { border-bottom: none; }

/* ═══════════════════════════════════════
   ANIMATIONS
═══════════════════════════════════════ */
@keyframes fadeSlideUp {
  from { opacity: 0; transform: translateY(20px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeIn {
  from { opacity: 0; } to { opacity: 1; }
}
@keyframes ringFill {
  from { stroke-dashoffset: 440; }
  to   { /* handled inline */ }
}
@keyframes shimmer {
  0%   { background-position: -400px 0; }
  100% { background-position:  400px 0; }
}
@keyframes pulse {
  0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(245,200,66,0.4); }
  50%       { opacity: 0.8; box-shadow: 0 0 0 6px rgba(245,200,66,0); }
}
@keyframes scanLine {
  0%   { transform: translateY(-100%); }
  100% { transform: translateY(100vh); }
}

.ani-0 { animation: fadeSlideUp 0.55s cubic-bezier(.16,1,.3,1) both; }
.ani-1 { animation: fadeSlideUp 0.55s 0.07s cubic-bezier(.16,1,.3,1) both; }
.ani-2 { animation: fadeSlideUp 0.55s 0.14s cubic-bezier(.16,1,.3,1) both; }
.ani-3 { animation: fadeSlideUp 0.55s 0.21s cubic-bezier(.16,1,.3,1) both; }
.ani-4 { animation: fadeSlideUp 0.55s 0.28s cubic-bezier(.16,1,.3,1) both; }
.ani-5 { animation: fadeSlideUp 0.55s 0.35s cubic-bezier(.16,1,.3,1) both; }

</style>
""", unsafe_allow_html=True)


# ── Primitives ────────────────────────────────────────────────────────────────

def divider(opacity: float = 0.06) -> str:
    return f'<div style="border-top:1px solid rgba(255,255,255,{opacity});margin:20px 0;"></div>'

def label(text: str, color: str = "var(--text-muted)") -> str:
    return f'''<div style="font-family:'IBM Plex Mono',monospace;font-size:9.5px;
text-transform:uppercase;letter-spacing:0.14em;color:{color};margin-bottom:8px;">{text}</div>'''

def card_open(ani: str = "ani-0", extra: str = "") -> str:
    return f'''<div class="{ani}" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);
padding:1.4rem 1.6rem;margin-bottom:1rem;
transition:border-color 0.2s ease,box-shadow 0.2s ease;{extra}"
onmouseover="this.style.borderColor='rgba(255,255,255,0.13)';this.style.boxShadow='0 8px 40px rgba(0,0,0,0.35)'"
onmouseout="this.style.borderColor='rgba(255,255,255,0.06)';this.style.boxShadow='none'">'''

def card_close() -> str:
    return '</div>'


# ── Pipeline step ─────────────────────────────────────────────────────────────

def pipeline_step(num: int, title: str, detail: str, done: bool = False):
    if done:
        num_html = f'''<div style="width:24px;height:24px;border-radius:50%;flex-shrink:0;
background:rgba(245,200,66,0.12);border:1.5px solid rgba(245,200,66,0.4);
display:flex;align-items:center;justify-content:center;font-size:10px;color:var(--gold);
animation:pulse 2.5s infinite;">✓</div>'''
        title_color = "var(--text-primary)"
        detail_color = "var(--gold-dim)"
    else:
        num_html = f'''<div style="width:24px;height:24px;border-radius:50%;flex-shrink:0;
background:var(--bg-overlay);border:1px solid var(--text-dim);
display:flex;align-items:center;justify-content:center;
font-family:'IBM Plex Mono',monospace;font-size:9px;color:var(--text-dim);">{num:02d}</div>'''
        title_color = "var(--text-muted)"
        detail_color = "var(--text-dim)"

    st.markdown(f'''<div style="display:flex;align-items:center;gap:10px;
padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.04);">
{num_html}
<div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:12.5px;
font-weight:500;color:{title_color};">{title}</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
color:{detail_color};margin-top:1px;">{detail}</div>
</div></div>''', unsafe_allow_html=True)


# ── Score ring (SVG) ──────────────────────────────────────────────────────────

def score_ring_html(pct: int) -> str:
    r = 54
    circ = 2 * 3.14159265 * r
    fill = circ * pct / 100
    gap  = circ - fill
    if pct >= 75:
        color, label_txt = "#F5C842", "STRONG"
        glow = "rgba(245,200,66,0.35)"
    elif pct >= 50:
        color, label_txt = "#FB923C", "MODERATE"
        glow = "rgba(251,146,60,0.35)"
    else:
        color, label_txt = "#FB7185", "WEAK"
        glow = "rgba(251,113,133,0.35)"

    return f'''<div style="display:flex;flex-direction:column;align-items:center;
padding:1.6rem 1rem;background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);">
  <div style="position:relative;width:136px;height:136px;margin-bottom:14px;">
    <svg width="136" height="136" viewBox="0 0 136 136">
      <!-- Track -->
      <circle cx="68" cy="68" r="{r}" fill="none"
        stroke="rgba(255,255,255,0.05)" stroke-width="10"/>
      <!-- Glow layer -->
      <circle cx="68" cy="68" r="{r}" fill="none"
        stroke="{color}" stroke-width="14" stroke-linecap="round"
        stroke-dasharray="{fill:.2f} {gap:.2f}"
        transform="rotate(-90 68 68)"
        style="filter:blur(6px);opacity:0.35;"/>
      <!-- Main arc -->
      <circle cx="68" cy="68" r="{r}" fill="none"
        stroke="{color}" stroke-width="9" stroke-linecap="round"
        stroke-dasharray="{fill:.2f} {gap:.2f}"
        transform="rotate(-90 68 68)"
        style="filter:drop-shadow(0 0 4px {glow});
               animation:fadeIn 1s 0.3s ease both;opacity:0;
               animation-fill-mode:forwards;"/>
    </svg>
    <div style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);
text-align:center;animation:fadeIn 0.5s 0.6s ease both;opacity:0;
animation-fill-mode:forwards;">
      <div style="font-family:'Playfair Display',serif;font-size:30px;
font-weight:900;color:{color};line-height:1;letter-spacing:-0.02em;">{pct}</div>
      <div style="font-family:'IBM Plex Mono',monospace;font-size:9px;
color:var(--text-muted);letter-spacing:0.12em;margin-top:2px;">PCT</div>
    </div>
  </div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
letter-spacing:0.16em;color:{color};background:rgba(255,255,255,0.04);
border:1px solid rgba(255,255,255,0.08);padding:4px 14px;border-radius:99px;">
    {label_txt} MATCH
  </div>
</div>'''


# ── Dimension bars ────────────────────────────────────────────────────────────

def dimension_bars_html(scores: dict) -> str:
    dims = [
        ("Skills Match",    scores.get("skills",     0)),
        ("Semantic Align",  scores.get("semantic",   0)),
        ("Experience",      scores.get("experience", 0)),
        ("Cloud / Infra",   scores.get("cloud_infra",0)),
    ]
    rows = ""
    for i, (name, val) in enumerate(dims):
        pct = round(val * 100)
        color = "#F5C842" if pct >= 75 else "#FB923C" if pct >= 50 else "#FB7185"
        # bar track with animated fill
        rows += f'''<div style="margin-bottom:16px;animation:fadeSlideUp 0.5s {i*0.08+0.1:.2f}s cubic-bezier(.16,1,.3,1) both;opacity:0;animation-fill-mode:forwards;">
  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:6px;">
    <span style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:var(--text-muted);">{name}</span>
    <span style="font-family:'Playfair Display',serif;font-size:16px;font-weight:700;color:{color};">{pct}</span>
  </div>
  <div style="height:3px;background:rgba(255,255,255,0.06);border-radius:99px;overflow:hidden;position:relative;">
    <div style="position:absolute;top:0;left:0;height:100%;width:{pct}%;
background:linear-gradient(90deg,{color}88,{color});
border-radius:99px;box-shadow:0 0 8px {color}88;"></div>
  </div>
</div>'''
    return f'''<div style="background:var(--bg-elevated);border:1px solid var(--border-subtle);
border-radius:var(--radius-lg);padding:1.4rem 1.6rem;">{rows}</div>'''


# ── Skill chip ────────────────────────────────────────────────────────────────

def skill_chip(skill: str, status: str) -> str:
    cfg = {
        "match":   ("#F5C842", "rgba(245,200,66,0.1)",  "rgba(245,200,66,0.22)",  "✦"),
        "partial": ("#FB923C", "rgba(251,146,60,0.1)",  "rgba(251,146,60,0.22)",  "◈"),
        "gap":     ("#FB7185", "rgba(251,113,133,0.1)", "rgba(251,113,133,0.22)", "◇"),
    }
    col, bg, bdr, ico = cfg.get(status, ("var(--text-muted)", "rgba(255,255,255,0.04)", "rgba(255,255,255,0.1)", "·"))
    return f'''<span title="{status}" style="display:inline-flex;align-items:center;gap:5px;
font-family:'IBM Plex Mono',monospace;font-size:11px;
padding:3px 10px 3px 8px;border-radius:5px;
background:{bg};border:1px solid {bdr};color:{col};
margin:3px 3px 3px 0;cursor:default;
transition:transform 0.12s ease,box-shadow 0.12s ease;white-space:nowrap;"
onmouseover="this.style.transform='translateY(-1px)';this.style.boxShadow='0 3px 10px {bdr}'"
onmouseout="this.style.transform='none';this.style.boxShadow='none'"
>{ico} {skill}</span>'''


# ── Skills panel (matched/partial/gaps) ──────────────────────────────────────

def skills_panel_html(title: str, icon: str, items: list, status: str, color: str, ani: str) -> str:
    chips = "".join(skill_chip(
        item["job_skill"] if isinstance(item, dict) else item, status
    ) for item in items)
    empty = f'<span style="font-family:IBM Plex Mono,monospace;font-size:11px;color:var(--text-dim);font-style:italic;">None detected</span>'
    count_bg = f"rgba({','.join(str(int(color.lstrip('#')[i:i+2],16)) for i in (0,2,4))},0.12)" if color.startswith('#') else "rgba(255,255,255,0.05)"
    return f'''<div class="{ani}" style="background:var(--bg-elevated);border:1px solid var(--border-subtle);
border-radius:var(--radius-lg);padding:1.4rem 1.6rem;height:100%;
transition:border-color 0.2s ease;"
onmouseover="this.style.borderColor='rgba(255,255,255,0.13)'"
onmouseout="this.style.borderColor='rgba(255,255,255,0.06)'">
  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
    <div style="display:flex;align-items:center;gap:7px;">
      <span style="font-size:14px;">{icon}</span>
      <span style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:600;color:{color};">{title}</span>
    </div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:11px;
background:{count_bg};border:1px solid {color}33;
color:{color};padding:2px 10px;border-radius:99px;">{len(items)}</div>
  </div>
  <div style="line-height:2.1;">{chips if items else empty}</div>
</div>'''


# ── Verdict card ──────────────────────────────────────────────────────────────

def verdict_card_html(explanation: dict) -> str:
    verdict = explanation.get("verdict", "")
    summary = explanation.get("summary", "")
    rec     = explanation.get("recommendation", "")
    source  = explanation.get("source", "rule-based")

    cfg = {
        "Strong match":   ("#F5C842", "rgba(245,200,66,0.08)",  "rgba(245,200,66,0.2)"),
        "Moderate match": ("#FB923C", "rgba(251,146,60,0.08)",  "rgba(251,146,60,0.2)"),
        "Weak match":     ("#FB7185", "rgba(251,113,133,0.08)", "rgba(251,113,133,0.2)"),
    }
    color, bg, border = cfg.get(verdict, ("var(--text-secondary)", "rgba(255,255,255,0.04)", "rgba(255,255,255,0.1)"))
    engine_badge = f'''<span style="font-family:'IBM Plex Mono',monospace;font-size:9px;
color:var(--text-dim);background:rgba(255,255,255,0.04);border:1px solid var(--border-subtle);
padding:2px 7px;border-radius:4px;margin-left:8px;">{"GPT-4o-mini" if "openai" in source else "rule engine"}</span>'''

    return f'''<div class="ani-2" style="background:{bg};border:1px solid {border};
border-radius:var(--radius-lg);padding:1.5rem 1.6rem;height:100%;">
  <div style="display:flex;align-items:center;margin-bottom:10px;">
    {label("AI Verdict", color)}
    {engine_badge}
  </div>
  <div style="font-family:'Playfair Display',serif;font-size:20px;font-weight:700;
color:{color};margin-bottom:12px;letter-spacing:-0.01em;">{verdict}</div>
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13.5px;
color:var(--text-secondary);line-height:1.7;margin-bottom:14px;">{summary}</div>
  <div style="background:rgba(0,0,0,0.25);border-left:2px solid {color};
border-radius:0 6px 6px 0;padding:10px 14px;
font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:{color};line-height:1.55;">
    {rec}
  </div>
</div>'''


# ── Strengths & Gaps ──────────────────────────────────────────────────────────

def strengths_gaps_html(strengths: list, gaps: list) -> str:
    def row(text, color, icon):
        return f'''<div style="display:flex;gap:10px;align-items:flex-start;
padding:9px 0;border-bottom:1px solid rgba(255,255,255,0.04);">
  <span style="color:{color};font-size:13px;flex-shrink:0;margin-top:1px;">{icon}</span>
  <span style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;
color:var(--text-secondary);line-height:1.55;">{text}</span>
</div>'''

    s_rows = "".join(row(s, "#2DD4BF", "◆") for s in strengths) or f'<div style="color:var(--text-dim);font-size:12px;font-family:IBM Plex Mono,monospace;">None identified</div>'
    g_rows = "".join(row(g, "#FB7185", "◆") for g in gaps)       or f'<div style="color:var(--text-dim);font-size:12px;font-family:IBM Plex Mono,monospace;">None identified</div>'

    return f'''<div style="background:var(--bg-elevated);border:1px solid var(--border-subtle);
border-radius:var(--radius-lg);padding:1.5rem 1.6rem;">
  <div style="margin-bottom:14px;">
    {label("Strengths", "#2DD4BF")}
    {s_rows}
  </div>
  <div style="margin-top:20px;">
    {label("Gaps &amp; Risks", "#FB7185")}
    {g_rows}
  </div>
</div>'''


# ── Candidate profile card ────────────────────────────────────────────────────

def profile_card_html(resume_data: dict) -> str:
    exp = resume_data.get("experience", [])
    edu = resume_data.get("education",  [])

    exp_rows = ""
    for e in exp:
        exp_rows += f'''<div style="display:flex;justify-content:space-between;align-items:center;
padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.04);">
  <span style="font-family:'IBM Plex Sans',sans-serif;font-size:12.5px;
color:var(--text-secondary);max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">{e['title'][:42]}</span>
  <span style="font-family:'IBM Plex Mono',monospace;font-size:10.5px;
color:var(--gold);background:var(--gold-bg);
padding:2px 8px;border-radius:4px;flex-shrink:0;margin-left:8px;">{e['duration']}</span>
</div>'''
    if not exp_rows:
        exp_rows = '<div style="font-family:IBM Plex Mono,monospace;font-size:11px;color:var(--text-dim);">No roles extracted</div>'

    edu_rows = ""
    for e in edu:
        edu_rows += f'''<div style="padding:5px 0;border-bottom:1px solid rgba(255,255,255,0.04);">
  <div style="font-family:'IBM Plex Sans',sans-serif;font-size:12.5px;color:var(--text-secondary);">{e['degree'][:55]}</div>
  {"<div style=\"font-family:'IBM Plex Mono',monospace;font-size:10px;color:var(--text-muted);margin-top:2px;\">" + e['year'] + "</div>" if e.get('year') else ''}
</div>'''

    stats = [
        (str(resume_data.get('word_count', 0)), "Words"),
        (str(len(resume_data.get('skills', []))), "Skills"),
        (str(len(exp)), "Roles"),
        (str(len(edu)), "Degrees"),
    ]
    stat_html = "".join(f'''<div style="text-align:center;">
  <div style="font-family:'Playfair Display',serif;font-size:20px;font-weight:700;color:var(--teal);">{v}</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:9px;color:var(--text-dim);text-transform:uppercase;letter-spacing:0.1em;">{l}</div>
</div>''' for v, l in stats)

    return f'''<div style="background:var(--bg-elevated);border:1px solid var(--border-subtle);
border-radius:var(--radius-lg);padding:1.5rem 1.6rem;">
  {label("Candidate Profile", "var(--teal)")}
  {label("Experience", "var(--text-muted)")}
  {exp_rows}
  {"<div style='margin-top:14px;'>" + label("Education", "var(--text-muted)") + edu_rows + "</div>" if edu_rows else ""}
  <div style="display:flex;justify-content:space-around;margin-top:16px;
padding-top:14px;border-top:1px solid rgba(255,255,255,0.06);">
    {stat_html}
  </div>
</div>'''


# ── History card ──────────────────────────────────────────────────────────────

def history_card_html(h: dict, index: int) -> str:
    pct     = round(h["scores"]["overall"] * 100)
    verdict = h["explanation"]["verdict"]
    summary = h["explanation"].get("summary","")[:130]
    color   = "#F5C842" if pct >= 75 else "#FB923C" if pct >= 50 else "#FB7185"
    return f'''<div class="ani-{min(index,5)}" style="background:var(--bg-elevated);
border:1px solid var(--border-subtle);border-radius:var(--radius-lg);
padding:1.2rem 1.6rem;margin-bottom:10px;display:flex;align-items:center;gap:20px;
transition:border-color 0.2s,box-shadow 0.2s;"
onmouseover="this.style.borderColor='rgba(255,255,255,0.13)';this.style.boxShadow='0 6px 30px rgba(0,0,0,0.3)'"
onmouseout="this.style.borderColor='rgba(255,255,255,0.06)';this.style.boxShadow='none'">
  <div style="text-align:center;min-width:56px;">
    <div style="font-family:'Playfair Display',serif;font-size:26px;font-weight:900;
color:{color};line-height:1;">{pct}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:8px;
color:var(--text-dim);letter-spacing:0.1em;">PCT</div>
  </div>
  <div style="width:1px;height:44px;background:rgba(255,255,255,0.07);flex-shrink:0;"></div>
  <div style="flex:1;min-width:0;">
    <div style="font-family:'IBM Plex Sans',sans-serif;font-size:13px;font-weight:600;
color:{color};margin-bottom:3px;">{verdict}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:10px;
color:var(--text-muted);margin-bottom:5px;">
      {h["n_matched"]} matched · {h["n_gaps"]} gaps
    </div>
    <div style="font-family:'IBM Plex Sans',sans-serif;font-size:12.5px;
color:var(--text-muted);line-height:1.5;overflow:hidden;
text-overflow:ellipsis;white-space:nowrap;">{summary}…</div>
  </div>
</div>'''
