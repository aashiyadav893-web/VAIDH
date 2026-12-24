import json
import uuid
from pathlib import Path

import streamlit as st


ROOT = Path(__file__).resolve().parent
OUTPUTS = ROOT / "outputs"
COURT_IMAGE = (
    "https://commons.wikimedia.org/wiki/Special:FilePath/"
    "Supreme_Court_of_India_-_200705.jpg"
)


st.set_page_config(
    page_title="VAIDH | Legal Intelligence",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# BRAND IDENTITY
# --------------------------------------------------

LOGO_SVG = """
<div class="hindi-emblem" aria-label="विधि विवेक प्रमाण">
    <span>विधि</span><i></i><span>विवेक</span><i></i><span>प्रमाण</span>
</div>
"""


# --------------------------------------------------
# GLOBAL DESIGN SYSTEM
# --------------------------------------------------

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600;700&family=Inter:wght@300;400;500;600&display=swap');

:root {
    --black: #080807;
    --panel: #11110F;
    --panel-raised: #191714;
    --white: #F1EEE6;
    --muted: #AAA69B;
    --brown: #76543E;
    --brown-light: #9A7357;
    --line: #34312D;
}

.stApp {
    background: var(--black);
    color: var(--white);
    font-family: 'Inter', sans-serif;
}

/* On the Home page, the court photograph continues behind every section. */
.stApp:has(.home-hero) {
    background-image: linear-gradient(rgba(8,8,7,.82), rgba(8,8,7,.88)),
                      url("COURT_IMAGE_PLACEHOLDER");
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

.block-container {
    max-width: 1480px !important;
    padding-top: 1.2rem !important;
    padding-bottom: 3rem !important;
}

[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

h1, h2, h3, h4 {
    color: var(--white) !important;
    font-family: 'Cormorant Garamond', serif !important;
    font-weight: 500 !important;
}

p, label, .stMarkdown { color: #D0CCC4; }
.stCaption { color: var(--muted) !important; }
hr { border-color: var(--line); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0B0A09;
    border-right: 1px solid #2E2A26;
}
[data-testid="stSidebar"] * { color: var(--white); }
[data-testid="stSidebar"] > div:first-child { padding-top: 1.3rem; }

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 5px 0 17px;
}
.sidebar-logo { width: 52px; height: 52px; flex: 0 0 52px; }
.sidebar-wordmark {
    font-family: 'Cormorant Garamond', serif;
    color: var(--white);
    font-size: 29px;
    letter-spacing: 5px;
    line-height: 1;
}
.sidebar-subtitle {
    color: #B99B85;
    font-size: 8px;
    letter-spacing: 2px;
    margin-top: 6px;
}
.sidebar-note {
    color: #8E877F;
    font-size: 9px;
    letter-spacing: 1.4px;
    line-height: 2;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label { display: none; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label {
    padding: 10px 12px;
    border-left: 2px solid transparent;
    border-radius: 1px;
    transition: background 180ms ease, border-color 180ms ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:hover {
    background: #1B1714;
    border-left-color: var(--brown-light);
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label > div:first-child { display: none; }
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label p {
    color: #C1BBB2;
    font-size: 12px;
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: #211B17;
    border-left-color: var(--brown-light);
}
[data-testid="stSidebar"] [data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p {
    color: var(--white);
    font-weight: 600;
}

/* Buttons */
.stButton > button {
    min-height: 44px;
    background: var(--white);
    color: #11100F;
    border: 1px solid var(--white);
    border-radius: 2px;
    padding: 0.65rem 1.2rem;
    font-family: 'Inter', sans-serif;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.1px;
    transition: transform 180ms ease, background 180ms ease,
                color 180ms ease, border-color 180ms ease;
}
.stButton > button:hover {
    background: var(--brown);
    color: var(--white);
    border-color: var(--brown);
    transform: translateY(-2px);
}
.stButton > button:active { transform: translateY(0); }

/* Inputs */
.stTextInput input, .stTextArea textarea, .stNumberInput input {
    background: #11110F;
    color: var(--white);
    border: 1px solid #51463E;
    border-radius: 2px;
}
.stSelectbox div[data-baseweb="select"] > div {
    background: #11110F;
    color: var(--white);
    border-color: #51463E;
}
.stFileUploader section {
    background: #11110F;
    border: 1px dashed #76543E;
}

/* Data surfaces */
div[data-testid="stMetric"] {
    background: #11110F;
    border: 1px solid var(--line);
    border-radius: 2px;
    padding: 17px;
}
[data-testid="stMetricValue"] { color: var(--white); }
[data-testid="stMetricLabel"] { color: var(--muted); }
[data-testid="stExpander"] {
    background: #11110F;
    border: 1px solid var(--line);
    border-radius: 2px;
}

/* Homepage: editorial hero */
.home-hero {
    min-height: 650px;
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background-color: #080807;
    background-image:
        linear-gradient(90deg, rgba(7,7,6,.97) 0%, rgba(7,7,6,.83) 42%, rgba(7,7,6,.38) 100%),
        linear-gradient(0deg, rgba(7,7,6,.88), transparent 48%),
        url("COURT_IMAGE_PLACEHOLDER");
    background-size: cover;
    background-position: center 44%;
    border: 1px solid #28221D;
    margin-bottom: 0;
    isolation: isolate;
}
.home-hero::before {
    content: "";
    position: absolute;
    inset: 0;
    z-index: -1;
    background: linear-gradient(115deg, transparent 40%, rgba(118,84,62,.15));
    animation: heroGlow 9s ease-in-out infinite alternate;
}
@keyframes heroGlow {
    from { opacity: .35; transform: translateX(-2%); }
    to { opacity: .85; transform: translateX(2%); }
}
.home-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 22px 5%;
    border-bottom: 1px solid rgba(241,238,230,.18);
}
.home-brand { display: flex; align-items: center; gap: 12px; }
.home-brand-logo { width: 46px; height: 46px; }
.home-brand-name {
    color: var(--white);
    font-family: 'Cormorant Garamond', serif;
    font-size: 26px;
    letter-spacing: 5px;
    line-height: 1;
}
.home-brand-caption {
    color: #C0A18B;
    font-size: 8px;
    letter-spacing: 2px;
    margin-top: 5px;
}
.home-top-note {
    color: #D8D0C8;
    font-family: 'Cormorant Garamond', serif;
    font-size: 17px;
    letter-spacing: 1px;
}
.home-hero-copy {
    width: min(760px, 86%);
    padding: 70px 0 72px 9%;
    animation: heroEnter 900ms cubic-bezier(.2,.7,.2,1) both;
}
@keyframes heroEnter {
    from { opacity: 0; transform: translateY(22px); }
    to { opacity: 1; transform: translateY(0); }
}
.home-kicker {
    display: flex;
    align-items: center;
    gap: 12px;
    color: #C0A18B;
    font-size: 9px;
    letter-spacing: 3px;
    margin-bottom: 25px;
}
.home-kicker::before {
    content: "";
    width: 35px;
    height: 1px;
    background: #9A7357;
}
.home-title {
    color: var(--white);
    font-family: 'Cormorant Garamond', serif;
    font-size: clamp(76px, 10vw, 126px);
    font-weight: 400;
    letter-spacing: 15px;
    line-height: .86;
    margin: 0;
    overflow: hidden;
}
.home-title span {
    display: inline-block;
    animation: titleRise 1.1s cubic-bezier(.2,.7,.2,1) both;
}
@keyframes titleRise {
    from { transform: translateY(110%); opacity: .1; }
    to { transform: translateY(0); opacity: 1; }
}
.home-headline {
    margin: 27px 0 0;
    color: var(--white);
    font-family: 'Cormorant Garamond', serif;
    font-size: clamp(29px, 3.7vw, 44px);
    font-weight: 400;
    line-height: 1.15;
    max-width: 610px;
}
.home-rule {
    width: 72px;
    height: 1px;
    background: #9A7357;
    margin: 22px 0;
}
.home-intro {
    max-width: 555px;
    color: #D0C9C0;
    font-size: 12px;
    font-weight: 300;
    line-height: 2;
}
.home-bottomline {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
    padding: 16px 5%;
    border-top: 1px solid rgba(241,238,230,.2);
    color: #D1C9C0;
    font-size: 8px;
    letter-spacing: 1.7px;
}
.home-bottomline span:first-child { color: #C0A18B; }

/* Moving typographic ribbon */
.home-marquee {
    overflow: hidden;
    white-space: nowrap;
    background: #17120F;
    border-bottom: 1px solid #3A2D25;
    padding: 17px 0;
}
.home-marquee-track {
    display: inline-flex;
    min-width: max-content;
    animation: marqueeMove 28s linear infinite;
}
.home-marquee-track span {
    color: #E5DDD4;
    font-family: 'Cormorant Garamond', serif;
    font-size: 20px;
    letter-spacing: 3px;
    padding: 0 28px;
}
.home-marquee-track b { color: #A17A5E; font-weight: 400; }
@keyframes marqueeMove {
    from { transform: translateX(0); }
    to { transform: translateX(-50%); }
}

/* Homepage sections */
.home-section {
    max-width: 1220px;
    margin: 78px auto;
    padding: 0 20px;
}
.home-eyebrow {
    color: #A98770;
    text-align: center;
    font-size: 9px;
    letter-spacing: 3px;
    margin-bottom: 13px;
}
.home-section-title {
    color: var(--white);
    text-align: center;
    font-family: 'Cormorant Garamond', serif;
    font-size: clamp(34px, 4vw, 48px);
    font-weight: 400;
    line-height: 1.1;
    margin: 0;
}
.home-section-copy {
    max-width: 680px;
    margin: 15px auto 38px;
    color: #AAA49B;
    text-align: center;
    font-size: 12px;
    line-height: 2;
}
.home-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1px;
    border: 1px solid #39332E;
    background: #39332E;
}
.home-card {
    position: relative;
    min-height: 195px;
    padding: 28px 26px;
    overflow: hidden;
    background: #11100F;
    transition: transform 260ms ease, background 260ms ease, box-shadow 260ms ease;
}
.home-card::after {
    content: "";
    position: absolute;
    left: 0;
    bottom: 0;
    width: 0;
    height: 2px;
    background: #9A7357;
    transition: width 320ms ease;
}
.home-card:hover {
    z-index: 1;
    transform: translateY(-5px);
    background: #1B1714;
    box-shadow: 0 15px 35px rgba(0,0,0,.3);
}
.home-card:hover::after { width: 100%; }
.home-card-number {
    color: #A98770;
    font-size: 9px;
    letter-spacing: 2px;
}
.home-card-title {
    color: var(--white);
    font-family: 'Cormorant Garamond', serif;
    font-size: 24px;
    margin: 17px 0 9px;
}
.home-card-text {
    color: #AAA49B;
    font-size: 11px;
    line-height: 1.9;
}
.home-steps {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 25px;
    margin-top: 38px;
}
.home-step {
    padding-top: 16px;
    border-top: 1px solid #76543E;
}
.home-step-number {
    color: #A98770;
    font-size: 9px;
    letter-spacing: 2px;
}
.home-step-title {
    color: var(--white);
    font-family: 'Cormorant Garamond', serif;
    font-size: 23px;
    margin: 12px 0 7px;
}
.home-step-copy {
    color: #AAA49B;
    font-size: 11px;
    line-height: 1.9;
}
.home-quote {
    max-width: 850px;
    margin: 80px auto;
    padding: 40px 25px;
    text-align: center;
    border-top: 1px solid #45372E;
    border-bottom: 1px solid #45372E;
}
.home-quote p {
    color: #E9E2D9;
    font-family: 'Cormorant Garamond', serif;
    font-size: clamp(24px, 3vw, 34px);
    line-height: 1.5;
}
.home-footer {
    padding: 28px 10px;
    border-top: 1px solid #302A25;
    color: #83786F;
    text-align: center;
    font-size: 8px;
    letter-spacing: 2.5px;
}

/* Scroll reveal for modern Chromium; simple fallback is above */
@supports (animation-timeline: view()) {
    .scroll-reveal {
        animation: revealOnScroll linear both;
        animation-timeline: view();
        animation-range: entry 0% cover 28%;
    }
    @keyframes revealOnScroll {
        from { opacity: .15; transform: translateY(28px); }
        to { opacity: 1; transform: translateY(0); }
    }
}

/* Keep motion optional */
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        animation-iteration-count: 1 !important;
        scroll-behavior: auto !important;
        transition-duration: .01ms !important;
    }
}

@media (max-width: 850px) {
    .home-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .home-steps { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .home-hero { min-height: 620px; background-position: 58% center; }
}
@media (max-width: 560px) {
    .home-hero { min-height: 640px; }
    .home-topbar { padding: 17px 5%; }
    .home-top-note { font-size: 12px; }
    .home-hero-copy { padding: 78px 7% 80px; width: 100%; }
    .home-title { font-size: 76px; letter-spacing: 8px; }
    .home-bottomline { flex-wrap: wrap; }
    .home-grid, .home-steps { grid-template-columns: 1fr; }
    .home-section { margin: 55px auto; }
}


/* Hindi wordmark: real Devanagari typography, not a generic icon */
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+Devanagari:wght@500;600;700&display=swap');
.hindi-emblem {
    display:flex; flex-direction:column; align-items:flex-start; gap:2px;
    color:#F1EEE6; font-family:'Noto Serif Devanagari',serif;
    font-size:17px; font-weight:600; line-height:1.35; letter-spacing:.2px;
}
.hindi-emblem i { width:32px; height:1px; background:#9A7357; margin:2px 0; }
.sidebar-brand { min-height:78px; align-items:flex-start; }
.sidebar-brand-copy { padding:4px 0; }
.sidebar-hindi {
    color:#D5C7BA; font-family:'Noto Serif Devanagari',serif;
    font-size:14px; letter-spacing:.2px; margin-top:8px;
}
.home-brand-logo {
    color:#F1EEE6; font-family:'Noto Serif Devanagari',serif;
    font-size:19px; line-height:1.35; border-left:2px solid #9A7357;
    padding-left:12px; min-width:125px;
}
.home-brand-logo span { color:#C7B6A7; font-size:11px; }
/* Remove Streamlit's top-left sidebar collapse/expand arrow */
[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"] { display:none !important; }
[data-testid="stHeader"] button[kind="header"] { display:none !important; }
/* Gentle entrance and staggered card motion */
.home-card { animation: cardEnter .75s cubic-bezier(.2,.7,.2,1) both; }
.home-card:nth-child(2) { animation-delay: .08s; }
.home-card:nth-child(3) { animation-delay: .16s; }
.home-card:nth-child(4) { animation-delay: .24s; }
.home-card:nth-child(5) { animation-delay: .32s; }
.home-card:nth-child(6) { animation-delay: .40s; }
@keyframes cardEnter {
    from { opacity:0; transform:translateY(18px); }
    to { opacity:1; transform:translateY(0); }
}
.sidebar-brand-copy { animation: brandEnter .65s ease both; }
@keyframes brandEnter { from {opacity:0; transform:translateX(-8px)} to {opacity:1; transform:translateX(0)} }

</style>
""".replace("COURT_IMAGE_PLACEHOLDER", COURT_IMAGE),
    unsafe_allow_html=True,
)


# --------------------------------------------------
# GENERAL HELPERS
# --------------------------------------------------

def load_json(path):
    file_path = ROOT / path

    if not file_path.exists():
        return None

    try:
        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return None


def show_metric(label, value):
    st.metric(label=label, value=value)


def open_page(page):
    st.session_state["selected_page"] = page


@st.cache_resource
def load_retriever():
    from modules.hybrid_retriever import HybridRetriever
    return HybridRetriever()


@st.cache_resource
def load_corpus():
    from prepare_reranker_data import load_documents

    documents = load_documents()
    return {doc["document_id"]: doc for doc in documents}


@st.cache_resource
def load_reranker_checkpoint(model_name):
    from evaluate_reranker import load_checkpoint

    checkpoint_path = OUTPUTS / "task3" / model_name
    return load_checkpoint(checkpoint_path)


def load_report(path):
    if not path.exists():
        return None

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return None


# --------------------------------------------------
# HOMEPAGE
# --------------------------------------------------

def render_vaidh_home():
    hero_html = """
    <section class="home-hero">
        <div class="home-topbar">
            <div class="home-brand">
                <div class="home-brand-logo">विधि<br><span>विवेक · प्रमाण</span></div>
                <div>
                    <div class="home-brand-name">VAIDH</div>
                    <div class="home-brand-caption">LEGAL INTELLIGENCE</div>
                </div>
            </div>
            <div class="home-top-note">Justice. Knowledge. Progress.</div>
        </div>

        <div class="home-hero-copy">
            <div class="home-kicker">AN INDIAN LEGAL INTELLIGENCE PLATFORM</div>
            <h1 class="home-title"><span>VAIDH</span></h1>
            <h2 class="home-headline">Legal intelligence.<br>Built on evidence.</h2>
            <div class="home-rule"></div>
            <p class="home-intro">
                A unified workspace for legal document understanding,
                intelligent research, claim verification and meeting analysis.
                VAIDH connects information with its available evidence so
                legal work can be examined with greater clarity.
            </p>
        </div>

        <div class="home-bottomline">
            <span>DOCUMENT INTELLIGENCE</span>
            <span>LEGAL RESEARCH</span>
            <span>EVIDENCE REVIEW</span>
            <span>MEETING ANALYSIS</span>
        </div>
    </section>

    <div class="home-marquee">
        <div class="home-marquee-track">
            <span>READ <b>✳</b> RETRIEVE <b>✳</b> VERIFY <b>✳</b> ORGANIZE <b>✳</b> ANALYZE <b>✳</b> </span>
            <span>READ <b>✳</b> RETRIEVE <b>✳</b> VERIFY <b>✳</b> ORGANIZE <b>✳</b> ANALYZE <b>✳</b> </span>
        </div>
    </div>
    """

    st.html(hero_html)

    st.markdown(
        """
        <section class="home-section scroll-reveal">
            <div class="home-eyebrow">THE VAIDH METHOD</div>
            <h2 class="home-section-title">From documents to decisions.</h2>
            <p class="home-section-copy">
                Legal work involves more than collecting information.
                It requires finding relevant material, examining supporting
                evidence and organizing the findings. VAIDH brings these
                stages into one connected workflow.
            </p>
            <div class="home-steps">
                <div class="home-step">
                    <div class="home-step-number">01 / INPUT</div>
                    <div class="home-step-title">Understand</div>
                    <div class="home-step-copy">
                        Extract text from legal PDFs, process scanned English
                        and Hindi documents, and identify legal entities.
                    </div>
                </div>
                <div class="home-step">
                    <div class="home-step-number">02 / DISCOVER</div>
                    <div class="home-step-title">Research</div>
                    <div class="home-step-copy">
                        Search the available legal corpus through lexical,
                        semantic and hybrid retrieval, followed by reranking.
                    </div>
                </div>
                <div class="home-step">
                    <div class="home-step-number">03 / EXAMINE</div>
                    <div class="home-step-title">Verify</div>
                    <div class="home-step-copy">
                        Compare claims with source documents and inspect
                        the passages supporting each available result.
                    </div>
                </div>
                <div class="home-step">
                    <div class="home-step-number">04 / ORGANIZE</div>
                    <div class="home-step-title">Analyze</div>
                    <div class="home-step-copy">
                        Organize meeting information, review client documents
                        and inspect evaluation results.
                    </div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <section class="home-section scroll-reveal">
            <div class="home-eyebrow">INSIDE THE PLATFORM</div>
            <h2 class="home-section-title">One workspace. Six capabilities.</h2>
            <p class="home-section-copy">
                Each module addresses a distinct stage of document
                intelligence and legal research.
            </p>
            <div class="home-grid">
                <div class="home-card">
                    <div class="home-card-number">01</div>
                    <div class="home-card-title">Document Management</div>
                    <div class="home-card-text">
                        PDF extraction, English and Hindi OCR, entity recognition,
                        duplicate detection and document version tracking.
                    </div>
                </div>
                <div class="home-card">
                    <div class="home-card-number">02</div>
                    <div class="home-card-title">Legal Research</div>
                    <div class="home-card-text">
                        Hybrid retrieval using lexical and semantic methods,
                        with optional trained passage reranking.
                    </div>
                </div>
                <div class="home-card">
                    <div class="home-card-number">03</div>
                    <div class="home-card-title">Claim Verification</div>
                    <div class="home-card-text">
                        Examine claims against available evidence and inspect
                        source documents, pages and supporting text.
                    </div>
                </div>
                <div class="home-card">
                    <div class="home-card-number">04</div>
                    <div class="home-card-title">Payment Comparison</div>
                    <div class="home-card-text">
                        Compare payment amounts, dates, payment status and
                        related evidence passages across documents.
                    </div>
                </div>
                <div class="home-card">
                    <div class="home-card-number">05</div>
                    <div class="home-card-title">Meeting Intelligence</div>
                    <div class="home-card-text">
                        Organize decisions, action items, deadlines, risks,
                        open questions and meeting statements.
                    </div>
                </div>
                <div class="home-card">
                    <div class="home-card-number">06</div>
                    <div class="home-card-title">Client Workspace</div>
                    <div class="home-card-text">
                        Review accessible public and client-specific documents
                        through the project's document-level access rules.
                    </div>
                </div>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # These are real Streamlit controls connected to existing pages.
    st.markdown("<div class='home-eyebrow'>GO TO WORKSPACE</div>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        st.button("OPEN DASHBOARD", use_container_width=True, key="home_dashboard", on_click=open_page, args=("Dashboard",))

    with col2:
        st.button("SEARCH LEGAL RECORDS", use_container_width=True, key="home_search", on_click=open_page, args=("Legal Search",))

    with col3:
        st.button("PROCESS A DOCUMENT", use_container_width=True, key="home_documents", on_click=open_page, args=("Document Management",))

    st.markdown(
        """
        <section class="home-quote scroll-reveal">
            <div class="home-eyebrow">THE PRINCIPLE</div>
            <p>
                Good legal research is not only about finding an answer.
                It is about understanding where that answer comes from.
            </p>
        </section>
        <div class="home-footer">
            VAIDH · LEGAL INTELLIGENCE · EVIDENCE-DRIVEN RESEARCH
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# UPLOADED DOCUMENT WORKSPACE STORAGE
# --------------------------------------------------

UPLOAD_DIR = ROOT / "data" / "uploads"
UPLOAD_REGISTRY = OUTPUTS / "upload_registry.json"
EXTRACTED_DIR = OUTPUTS / "document_text"


def read_upload_registry():
    data = load_json("outputs/upload_registry.json")
    return data if isinstance(data, list) else []


def save_upload_registry(records):
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    temporary = UPLOAD_REGISTRY.with_suffix(".tmp")
    temporary.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(UPLOAD_REGISTRY)


def update_upload_record(filename, **updates):
    records = read_upload_registry()
    record = next((item for item in records if item.get("stored_name") == filename), None)
    if record is None:
        record = {"stored_name": filename}
        records.append(record)
    record.update(updates)
    save_upload_registry(records)


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

pages = [
    "Home",
    "Dashboard",
    "Document Management",
    "My Documents",
    "Legal Search",
    "Legal Analysis",
    "Meeting Intelligence",
    "Client Workspace",
    "Evaluation & Monitoring",
    "Help",
]

if "selected_page" not in st.session_state:
    st.session_state["selected_page"] = "Home"

st.sidebar.markdown(
    f"""
    <div class="sidebar-brand">
        <div class="sidebar-brand-copy">
            <div class="sidebar-wordmark">VAIDH</div>
            <div class="sidebar-hindi">विधि · विवेक · प्रमाण</div>
            <div class="sidebar-subtitle">LEGAL INTELLIGENCE</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.divider()

selected_page = st.sidebar.radio(
    "Navigation",
    pages,
    key="selected_page",
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown(
    """
    <div class="sidebar-note">
        APPLIED AI PROJECT<br>
        EVIDENCE-DRIVEN RESEARCH<br>
        LOCAL PROTOTYPE
    </div>
    """,
    unsafe_allow_html=True,
)


# --------------------------------------------------
# HOME
# --------------------------------------------------

if selected_page == "Home":
    render_vaidh_home()


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

elif selected_page == "Dashboard":
    st.title("VAIDH")
    st.subheader("Legal Document Intelligence Dashboard")
    st.write(
        "A unified workspace for document processing, legal retrieval, "
        "evidence analysis and meeting intelligence."
    )
    st.divider()

    processed = load_json("outputs/processed_documents.json")
    versions = load_json("outputs/document_versions.json")
    ocr = load_json("outputs/ocr_evaluation.json")
    retrieval = load_json("outputs/retrieval_evaluation_summary.json")
    reranker = load_json("outputs/task3/public_reranker_summary.json")
    claims = load_json("outputs/task4/claim_checker_evaluation.json")
    meeting = load_json(
        "outputs/task4/transformer/public_evaluation/public_eval_metrics.json"
    )
    benchmark = load_json("outputs/task5/performance_benchmark.json")

    documents = processed.get("documents", []) if isinstance(processed, dict) else []
    version_count = len(versions) if isinstance(versions, list) else 0

    col1, col2, col3 = st.columns(3)
    with col1:
        show_metric("Processed documents", len(documents))
    with col2:
        show_metric("Registered versions", version_count)
    with col3:
        show_metric("OCR evaluation", "Available" if ocr is not None else "Not found")

    st.divider()
    st.subheader("Project modules")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("Task 1 - Document Processing")
        st.write("PDF extraction, OCR, duplicate detection and version tracking.")
        st.markdown("Task 2 - Legal Retrieval")
        st.write("BM25, dense retrieval, hybrid search and knowledge graph.")
        st.markdown("Task 3 - Passage Reranking")
        st.write("Feature-based reranking of retrieved legal passages.")

    with col2:
        st.markdown("Task 4 - Legal and Meeting Analysis")
        st.write("Claim checking, evidence verification and meeting intelligence.")
        st.markdown("Task 5 - System Reliability")
        st.write("Performance benchmarking, access checks and failure diagnostics.")

    st.divider()
    st.subheader("Available evaluation reports")
    reports = {
        "OCR evaluation": ocr,
        "Retrieval evaluation": retrieval,
        "Public reranker evaluation": reranker,
        "Claim checker evaluation": claims,
        "Meeting model evaluation": meeting,
        "Performance benchmark": benchmark,
    }

    for name, report in reports.items():
        if report is not None:
            st.success(f"{name}: Report found")
        else:
            st.warning(f"{name}: Report not found")

    st.caption(
        "Dashboard values are read from saved project outputs. "
        "A report being available does not mean its model is currently running."
    )


# --------------------------------------------------
# DOCUMENT MANAGEMENT
# --------------------------------------------------

elif selected_page == "Document Management":
    from modules.document_processor import extract_pdf_text
    from modules.version_tracker import register_document
    from modules.ner import extract_entities

    st.title("Document Management")
    st.write("Upload a legal PDF, register it and extract text and legal entities.")

    uploaded_file = st.file_uploader("Upload legal document", type=["pdf"])
    client_id = st.selectbox("Select client", ["client_a", "client_b"])
    language = st.selectbox(
        "Document language",
        ["en", "hi"],
        format_func=lambda x: "English" if x == "en" else "Hindi",
    )
    force_ocr = st.checkbox("Force OCR")

    if uploaded_file is not None and st.button("Process Document"):
        try:
            upload_dir = ROOT / "data" / "uploads"
            upload_dir.mkdir(parents=True, exist_ok=True)

            safe_name = Path(uploaded_file.name).name
            unique_name = f"{uuid.uuid4().hex}_{safe_name}"
            file_path = upload_dir / unique_name
            file_path.write_bytes(uploaded_file.getvalue())
            from datetime import datetime
            update_upload_record(
                unique_name,
                original_name=safe_name,
                client_id=client_id,
                uploaded_at=datetime.now().astimezone().strftime("%Y-%m-%d %H:%M"),
                status="Processing",
                pages=None,
            )

            registration = register_document(file_path, client_id)

            if registration.get("status") == "duplicate":
                st.warning("This document is already registered for this client.")
            elif registration.get("status") == "error":
                st.error(registration.get("message", "Registration failed."))
                st.stop()
            else:
                st.success("Document registered successfully.")

            pages_result = extract_pdf_text(
                file_path,
                language=language,
                force_ocr=force_ocr,
            )
            full_text = "\n".join(page["text"] for page in pages_result)
            EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
            (EXTRACTED_DIR / f"{file_path.stem}.json").write_text(
                json.dumps(pages_result, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            update_upload_record(unique_name, status="Processed", pages=len(pages_result))

            st.subheader("Extraction Results")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Pages extracted", len(pages_result))
            with col2:
                st.metric("Characters extracted", len(full_text))

            for page in pages_result:
                with st.expander(f"Page {page['page']} - {page['method'].upper()}"):
                    st.text_area(
                        "Extracted text",
                        page["text"],
                        height=200,
                        key=f"page_{unique_name}_{page['page']}",
                    )

            entities = extract_entities(full_text)
            st.subheader("Extracted Legal Entities")
            if entities:
                st.dataframe(entities, use_container_width=True)
            else:
                st.info("No legal entities were identified.")

        except Exception as error:
            if "unique_name" in locals():
                update_upload_record(unique_name, status="Failed", error=str(error))
            st.error(f"Processing failed: {error}")


# --------------------------------------------------
# MY DOCUMENTS WORKSPACE
# --------------------------------------------------

elif selected_page == "My Documents":
    st.title("My Documents")
    st.write("A persistent workspace for uploaded legal PDFs and their processing status.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)
    records = read_upload_registry()
    record_by_name = {item.get("stored_name"): item for item in records}
    files = sorted(UPLOAD_DIR.glob("*.pdf"), key=lambda item: item.stat().st_mtime, reverse=True)

    if not files:
        st.info("No documents uploaded yet. Go to Document Management to upload your first PDF.")
    else:
        total = len(files)
        processed = sum(record_by_name.get(f.name, {}).get("status") == "Processed" for f in files)
        processing = sum(record_by_name.get(f.name, {}).get("status") == "Processing" for f in files)
        c1, c2, c3 = st.columns(3)
        c1.metric("Uploaded documents", total)
        c2.metric("Processed", processed)
        c3.metric("In progress", processing)

        rows = []
        for file_path in files:
            record = record_by_name.get(file_path.name, {})
            rows.append({
                "Document": record.get("original_name", file_path.name.split("_", 1)[-1]),
                "Client": record.get("client_id", "Not recorded"),
                "Uploaded": record.get("uploaded_at", "Earlier upload"),
                "Status": record.get("status", "Uploaded"),
                "Pages": record.get("pages", "—"),
            })
        st.dataframe(rows, use_container_width=True, hide_index=True)

        choices = {record_by_name.get(f.name, {}).get("original_name", f.name.split("_", 1)[-1]): f for f in files}
        selected_label = st.selectbox("Open a document", list(choices.keys()))
        selected_file = choices[selected_label]
        selected_record = record_by_name.get(selected_file.name, {})
        st.markdown(f"**Current document:** {selected_label}")
        st.caption(f"Client: {selected_record.get('client_id', 'Not recorded')} · Status: {selected_record.get('status', 'Uploaded')}")

        text_file = EXTRACTED_DIR / f"{selected_file.stem}.json"
        if text_file.exists():
            try:
                extracted = json.loads(text_file.read_text(encoding="utf-8"))
                st.subheader("Extracted document text")
                for page_item in extracted:
                    with st.expander(f"Page {page_item.get('page', '?')} · {page_item.get('method', 'TEXT').upper()}"):
                        st.text_area("Page content", page_item.get("text", ""), height=220, key=f"workspace_{selected_file.stem}_{page_item.get('page', 0)}")
            except (OSError, json.JSONDecodeError):
                st.warning("Saved extraction text could not be read.")
        else:
            st.info("No saved extraction is available for this file yet. Process it from Document Management.")

        with st.expander("File details"):
            st.write("Stored filename:", selected_file.name)
            st.write("File size (KB):", round(selected_file.stat().st_size / 1024, 1))
            st.write("Saved location:", str(selected_file.relative_to(ROOT)))


# --------------------------------------------------
# LEGAL SEARCH
# --------------------------------------------------

elif selected_page == "Legal Search":
    import evaluate_reranker

    st.title("Legal Search and Retrieval")
    st.write("Search the legal corpus using hybrid retrieval and trained passage reranking.")

    try:
        corpus = load_corpus()
        available_documents = len(corpus)

        if available_documents == 0:
            st.warning("No documents are available in the legal corpus.")
        else:
            st.caption(f"Documents available in corpus: {available_documents}")
            query = st.text_area(
                "Enter your legal question",
                placeholder=(
                    "What limit does Section 74 place on "
                    "compensation for a contractual penalty?"
                ),
            )
            top_k = st.slider(
                "Number of results",
                min_value=1,
                max_value=available_documents,
                value=min(10, available_documents),
            )
            search_mode = st.radio(
                "Search mode",
                [
                    "Hybrid Search",
                    "Hybrid + Full Reranker",
                    "Hybrid + No-Bigram Reranker",
                ],
            )

            if st.button("Search Legal Corpus"):
                if not query.strip():
                    st.warning("Please enter a legal question.")
                else:
                    try:
                        with st.spinner("Searching legal documents..."):
                            retriever = load_retriever()
                            hybrid_results = retriever.search(
                                query,
                                top_k=available_documents,
                            )
                            final_results = []

                            if search_mode == "Hybrid Search":
                                final_results = hybrid_results[:top_k]
                            else:
                                checkpoint_name = (
                                    "final_reranker_full.json"
                                    if search_mode == "Hybrid + Full Reranker"
                                    else "final_reranker_no_bigram.json"
                                )
                                checkpoint = load_reranker_checkpoint(checkpoint_name)
                                evaluate_reranker.TOP_PASSAGES = top_k
                                candidates = evaluate_reranker.build_candidate_pool(
                                    query,
                                    hybrid_results,
                                    corpus,
                                    checkpoint["idf"],
                                )
                                ranked_results = evaluate_reranker.rerank_candidates(
                                    query,
                                    candidates,
                                    checkpoint,
                                )
                                final_results = ranked_results[:top_k]

                        st.success(
                            f"Retrieved {len(hybrid_results)} documents. "
                            f"Displaying {len(final_results)} results."
                        )
                        if not final_results:
                            st.warning("No matching passages were found.")

                        for index, result in enumerate(final_results, start=1):
                            title = result.get("title", result.get("court", "Legal passage"))
                            with st.expander(f"Result {index} - {title}", expanded=(index == 1)):
                                st.write("Document ID:", result.get("document_id", "N/A"))
                                st.write("Court:", result.get("court", "N/A"))
                                st.write("Decision date:", result.get("decision_date", "Not available"))

                                if "reranker_score" in result:
                                    st.write("Reranker score:", round(result["reranker_score"], 6))
                                else:
                                    st.write("Hybrid relevance score:", result.get("score", "N/A"))

                                passage_text = result.get(
                                    "passage",
                                    result.get("text", "No passage available."),
                                )
                                st.write("Passage")
                                st.write(passage_text)

                    except Exception as error:
                        st.error(f"Search failed: {error}")

    except Exception as error:
        st.error(f"Could not load the legal corpus: {error}")


# --------------------------------------------------
# LEGAL ANALYSIS
# --------------------------------------------------

elif selected_page == "Legal Analysis":
    st.title("Legal Analysis")
    st.subheader("Claim and Evidence Verification")

    from check_claims import load_claims, check_one_claim

    try:
        available_claims = load_claims()
        if not available_claims:
            st.warning("No claims are available for verification.")
        else:
            st.write(f"Total claims available: {len(available_claims)}")

            if st.button("Run Claim Verification"):
                st.session_state["claim_results"] = [
                    check_one_claim(claim) for claim in available_claims
                ]

            if "claim_results" in st.session_state:
                results = st.session_state["claim_results"]
                supported = sum(item["decision"] == "SUPPORTED" for item in results)
                unsupported = sum(item["decision"] == "UNSUPPORTED" for item in results)
                needs_review = sum(item["decision"] == "NEEDS_REVIEW" for item in results)

                col1, col2, col3 = st.columns(3)
                col1.metric("Supported", supported)
                col2.metric("Unsupported", unsupported)
                col3.metric("Needs Review", needs_review)

                st.subheader("Claim Verification Results")
                for item in results:
                    with st.expander(
                        f"{item.get('claim_id', 'Unknown')} - {item['decision']}"
                    ):
                        st.write("Matter:", item.get("matter_id", ""))
                        st.write("Decision:", item["decision"])
                        st.write("Reason:", item["reason"])
                        st.write("Evidence verified:", item.get("evidence_verified", False))
                        if item.get("source_document"):
                            st.write("Source document:", item["source_document"])
                        if item.get("source_page"):
                            st.write("Source page:", item["source_page"])
                        if item.get("supporting_text"):
                            st.write("Supporting evidence:")
                            st.write(item["supporting_text"])

    except Exception as error:
        st.error(f"Claim verification failed: {error}")

    st.divider()
    st.subheader("Payment Evidence Comparison")
    from compare_evidence import build_comparison

    try:
        if st.button("Run Payment Evidence Comparison"):
            st.session_state["payment_comparison"] = build_comparison()

        if "payment_comparison" in st.session_state:
            comparison = st.session_state["payment_comparison"]
            for document_name, details in comparison.items():
                with st.expander(document_name.replace("_", " ").title()):
                    st.write("Payment status:", details["payment_status"])
                    st.write(
                        "Amounts mentioned:",
                        ", ".join(details["amounts_mentioned"]) or "None",
                    )
                    st.write(
                        "Payment dates mentioned:",
                        ", ".join(details["payment_dates_mentioned"]) or "None",
                    )
                    st.write("Evidence passages:")
                    for evidence in details["evidence"]:
                        st.write(f"Page {evidence['page']}: {evidence['sentence']}")

    except Exception as error:
        st.error(f"Payment comparison failed: {error}")


# --------------------------------------------------
# MEETING INTELLIGENCE
# --------------------------------------------------

elif selected_page == "Meeting Intelligence":
    st.title("Meeting Intelligence")

    minutes_path = (
        OUTPUTS / "task4" / "client_a_minutes" / "client_a_final_minutes.json"
    )

    if not minutes_path.exists():
        st.error("Final meeting minutes file was not found.")
    else:
        try:
            with minutes_path.open("r", encoding="utf-8") as file:
                minutes = json.load(file)

            verification = minutes.get("evidence_verification", {})
            sections = minutes.get("sections", {})

            st.subheader("Meeting Overview")
            st.write("Meeting ID:", minutes.get("meeting_id", "Unknown"))

            col1, col2, col3 = st.columns(3)
            col1.metric("Total Evidence Spans", verification.get("total_spans", 0))
            col2.metric("Verified Spans", verification.get("verified", 0))
            col3.metric("Mismatched Spans", verification.get("mismatched", 0))
            st.metric("Missing Predictions", verification.get("missing_predictions", 0))

            st.divider()
            st.subheader("Meeting Summary")
            for section_name, items in sections.items():
                st.write(f"{section_name.replace('_', ' ').title()}: {len(items)}")

            st.divider()
            st.subheader("Meeting Details")
            for section_name, items in sections.items():
                with st.expander(section_name.replace("_", " ").title()):
                    if not items:
                        st.write("No records available.")
                        continue
                    for item in items:
                        st.write("Speaker:", item.get("speaker", "Unknown"))
                        st.write("Final Category:", item.get("final_role", "Unknown"))
                        st.write("Original Prediction:", item.get("predicted_role", "Unknown"))
                        st.write("Statement:", item.get("statement", ""))
                        if item.get("reviewed_role_override"):
                            st.write("This category was manually reviewed.")
                        st.divider()

        except (json.JSONDecodeError, OSError) as error:
            st.error(f"Could not read meeting minutes: {error}")


# --------------------------------------------------
# CLIENT WORKSPACE
# --------------------------------------------------

elif selected_page == "Client Workspace":
    st.title("Client Workspace")
    from modules.access_control import get_accessible_documents

    client_id = st.selectbox("Client ID", ["client_a", "client_b"])

    try:
        documents = get_accessible_documents(client_id)
        st.subheader("Accessible Documents")

        total = len(documents)
        private_count = sum(1 for doc in documents if doc["is_private"])
        public_count = total - private_count

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Documents", total)
        col2.metric("Public Documents", public_count)
        col3.metric("Private Documents", private_count)

        st.divider()
        if not documents:
            st.info("No accessible documents found.")
        else:
            for document in documents:
                with st.expander(document["filename"]):
                    st.write("Source Type:", document.get("source_type", "Unknown"))
                    st.write("Client ID:", document.get("client_id") or "Public")
                    st.write("Access:", "Private" if document["is_private"] else "Public")

                    pages_data = document.get("pages", [])
                    st.write("Number of Pages:", len(pages_data))
                    if pages_data:
                        page_numbers = [page["page"] for page in pages_data]
                        selected_document_page = st.selectbox(
                            "Select Page",
                            page_numbers,
                            key=f"{client_id}_{document['filename']}",
                        )
                        page_data = next(
                            page for page in pages_data
                            if page["page"] == selected_document_page
                        )
                        st.text_area(
                            "Extracted Document Text",
                            page_data["text"],
                            height=250,
                            key=f"text_{client_id}_{document['filename']}",
                        )

    except Exception as error:
        st.error(f"Unable to load client documents: {error}")


# --------------------------------------------------
# EVALUATION AND MONITORING
# --------------------------------------------------

elif selected_page == "Evaluation & Monitoring":
    st.title("Evaluation & Monitoring")

    st.subheader("OCR Evaluation")
    ocr = load_report(OUTPUTS / "ocr_evaluation.json")
    if ocr:
        st.dataframe(ocr, use_container_width=True)
    else:
        st.warning("OCR report unavailable.")

    st.divider()
    st.subheader("Legal Retrieval Evaluation")
    retrieval = load_report(OUTPUTS / "retrieval_evaluation_summary.json")
    if retrieval:
        retrieval_rows = [
            {
                "Method": method,
                "Recall@5": metrics["Recall@5"],
                "MRR@5": metrics["MRR@5"],
                "Evaluated Queries": metrics["evaluated_queries"],
            }
            for method, metrics in retrieval.items()
        ]
        st.dataframe(retrieval_rows, use_container_width=True)
    else:
        st.warning("Retrieval report unavailable.")

    st.divider()
    st.subheader("Reranker Evaluation")
    reranker = load_report(OUTPUTS / "task3" / "public_reranker_summary.json")
    if reranker:
        reranker_rows = [
            {
                "Method": method,
                "Recall@5": metrics["Recall@5"],
                "MRR@5": metrics["MRR@5"],
                "Evaluated Queries": metrics["evaluated_queries"],
            }
            for method, metrics in reranker.items()
        ]
        st.dataframe(reranker_rows, use_container_width=True)
    else:
        st.warning("Reranker report unavailable.")

    st.divider()
    st.subheader("Claim Checker Evaluation")
    claims = load_report(OUTPUTS / "task4" / "claim_checker_evaluation.json")
    if claims:
        col1, col2, col3 = st.columns(3)
        col1.metric("Accuracy", f"{claims['accuracy'] * 100:.1f}%")
        col2.metric("Total Claims", claims["total_claims"])
        col3.metric("False Acceptances", claims["false_acceptances"])
    else:
        st.warning("Claim checker report unavailable.")

    st.divider()
    st.subheader("Meeting Model Evaluation")
    meeting = load_report(
        OUTPUTS / "task4" / "transformer" / "public_evaluation" / "public_eval_metrics.json"
    )
    if meeting:
        col1, col2, col3 = st.columns(3)
        col1.metric("Accuracy", f"{meeting['accuracy'] * 100:.2f}%")
        col2.metric("Macro F1", f"{meeting['macro_f1'] * 100:.2f}%")
        col3.metric("Evaluation Spans", meeting["total_spans"])

        report = meeting.get("classification_report", {})
        if report:
            st.write("Class-wise Performance")
            class_rows = [
                {
                    "Class": label,
                    "Precision": values["precision"],
                    "Recall": values["recall"],
                    "F1 Score": values["f1-score"],
                    "Support": int(values["support"]),
                }
                for label, values in report.items()
                if isinstance(values, dict) and "precision" in values
            ]
            st.dataframe(class_rows, use_container_width=True)
    else:
        st.warning("Meeting model report unavailable.")

    st.divider()
    st.subheader("Performance Benchmark")
    benchmark = load_report(OUTPUTS / "task5" / "performance_benchmark.json")
    if benchmark:
        try:
            baseline = benchmark["baseline"]["summary"]
            optimized = benchmark["optimized"]["summary"]
            if baseline["median_latency_ms"]:
                latency_improvement = (
                    (baseline["median_latency_ms"] - optimized["median_latency_ms"])
                    / baseline["median_latency_ms"]
                ) * 100
            else:
                latency_improvement = 0.0

            col1, col2, col3 = st.columns(3)
            col1.metric("Baseline Latency", f"{baseline['median_latency_ms']:.2f} ms")
            col2.metric(
                "Optimized Latency",
                f"{optimized['median_latency_ms']:.2f} ms",
                f"{latency_improvement:.1f}% change",
            )
            col3.metric("Recall@5", f"{optimized['recall_at_5'] * 100:.1f}%")

            benchmark_rows = [
                {
                    "Metric": "Recall@5",
                    "Baseline": baseline["recall_at_5"],
                    "Optimized": optimized["recall_at_5"],
                },
                {
                    "Metric": "MRR@5",
                    "Baseline": baseline["mrr_at_5"],
                    "Optimized": optimized["mrr_at_5"],
                },
                {
                    "Metric": "Median Latency (ms)",
                    "Baseline": baseline["median_latency_ms"],
                    "Optimized": optimized["median_latency_ms"],
                },
                {
                    "Metric": "Average Peak RAM (MB)",
                    "Baseline": baseline["average_peak_process_ram_mb"],
                    "Optimized": optimized["average_peak_process_ram_mb"],
                },
            ]
            st.dataframe(benchmark_rows, use_container_width=True)
        except (KeyError, TypeError, ValueError) as error:
            st.error(f"Performance benchmark has an unexpected format: {error}")
    else:
        st.warning("Performance benchmark report unavailable.")


# --------------------------------------------------
# HELP AND HOW TO USE VAIDH
# --------------------------------------------------

elif selected_page == "Help":
    st.title("Help Centre")
    st.subheader("How to use VAIDH")
    st.write(
        "VAIDH is a legal document intelligence and research prototype. "
        "Use the navigation panel to move between its working modules."
    )
    st.divider()

    with st.expander("1. Dashboard — project overview", expanded=True):
        st.write(
            "Open Dashboard to see saved document counts, registered versions, "
            "and whether evaluation reports are present. The dashboard reads "
            "existing output files; it does not start model training or processing."
        )

    with st.expander("2. Document Management — upload and extract a PDF"):
        st.write(
            "Choose a PDF, select the client, choose English or Hindi, and enable "
            "Force OCR only when you want OCR to run even if selectable text exists. "
            "Click Process Document. VAIDH registers the document, extracts page text, "
            "and displays detected legal entities."
        )
        st.info(
            "Important: document registration and text extraction do not automatically "
            "add the uploaded file to the pre-built Legal Search corpus."
        )

    with st.expander("3. Legal Search — find relevant passages"):
        st.write(
            "Enter a legal question, choose the number of results, and select a search mode. "
            "Hybrid Search combines lexical and semantic retrieval. The two other modes "
            "apply the corresponding trained passage reranker. Open each result to inspect "
            "its source details and passage."
        )
        st.info("Search runs against the corpus configured in this project, not every uploaded PDF.")

    with st.expander("4. Legal Analysis — check claims and payment evidence"):
        st.write(
            "Click Run Claim Verification to compare the prepared claims with available "
            "evidence. Review each decision, reason, source document and supporting text. "
            "Use Run Payment Evidence Comparison to inspect extracted amounts, dates, "
            "payment status and evidence passages."
        )

    with st.expander("5. Meeting Intelligence — review meeting records"):
        st.write(
            "This page loads the prepared client meeting minutes file and organizes "
            "the available sections, speaker information, statements and evidence checks."
        )

    with st.expander("6. Client Workspace — inspect accessible documents"):
        st.write(
            "Choose client_a or client_b to view documents permitted by the project's "
            "document-level access rules. Expand a document and select a page to read "
            "its extracted text. This prototype does not provide user login or "
            "authentication; the client selector is for demonstrating access filtering."
        )

    with st.expander("7. Evaluation & Monitoring — inspect model reports"):
        st.write(
            "Review saved OCR, retrieval, reranker, claim-checker, meeting-model and "
            "performance benchmark results. These are recorded evaluation outputs, "
            "not live monitoring of a deployed production service."
        )

    st.divider()
    st.subheader("A few important notes")
    st.markdown("""
- Use the Help Centre whenever you are unsure which module to open.
- Keep the original PDF files available; the app stores uploaded copies in `data/uploads`.
- Legal Search uses the configured corpus. Uploading a document is a separate workflow.
- VAIDH supports research and evidence review. It does not provide legal advice or replace review by a qualified legal professional.
""")
