"""THE HIDDEN DISSATISFACTION CHALLENGE - interactive class presentation (Group 01).

Audience:  open the public URL (QR code) and vote from a phone.
Presenter: open the same URL with ?presenter=<PRESENTER_KEY> on the projected laptop.
"""
import html
import io
import json
import os
import uuid
from pathlib import Path

import qrcode
import streamlit as st

from game_state import GameState

st.set_page_config(page_title="The Hidden Dissatisfaction Challenge", page_icon="⭐",
                   layout="wide", initial_sidebar_state="collapsed")

BASE = Path(__file__).parent
REVIEWS = json.loads((BASE / "data" / "reviews.json").read_text(encoding="utf-8"))["reviews"]
N_ROUNDS = len(REVIEWS)
STAGES = (["welcome"] + [f"round{i}" for i in range(N_ROUNDS)]
          + ["score", "numbers", "segment", "recommendations", "closing"])
PRESENTER_KEY = os.environ.get("PRESENTER_KEY", "group01")
REFRESH = "2s"  # how often phones and the presenter screen pick up new votes / stages

NAVY, CORAL, GREEN, GREY = "#0B1A33", "#FF5A4E", "#2ECC71", "#AEB7C7"


@st.cache_resource
def get_game():
    """One shared game for every browser connected to this server."""
    return GameState(N_ROUNDS, len(STAGES))


def public_url():
    """Public address for the QR code. Render sets RENDER_EXTERNAL_URL automatically;
    APP_URL can override it. Returns None locally so we never encode localhost."""
    url = (os.environ.get("APP_URL") or os.environ.get("RENDER_EXTERNAL_URL") or "").strip()
    if not url or "localhost" in url or "127.0.0.1" in url:
        return None
    return url.rstrip("/")


@st.cache_data
def qr_png(url):
    img = qrcode.make(url, box_size=10, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ----------------------------------------------------------------------------- styling
st.markdown(f"""
<style>
#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stToolbar"] {{display:none !important;}}
.block-container {{padding-top:1.6rem; padding-bottom:2rem; max-width:1200px;}}
@keyframes fadeUp {{from {{opacity:0; transform:translateY(12px);}} to {{opacity:1; transform:none;}}}}
.fade {{animation: fadeUp .6s ease-out both;}}
.eyebrow {{color:{CORAL}; letter-spacing:.18em; font-weight:700; font-size:.85rem; text-transform:uppercase;}}
.title {{font-size:clamp(2rem,5vw,3.6rem); font-weight:800; line-height:1.05; margin:.2rem 0 .4rem;}}
.subtitle {{font-size:clamp(1.1rem,2.4vw,1.7rem); color:{GREY}; font-style:italic;}}
.h2 {{font-size:clamp(1.5rem,3.4vw,2.4rem); font-weight:800; margin:.2rem 0 1rem;}}
.card {{background:#14284B; border-radius:18px; padding:1.4rem 1.6rem; margin-bottom:1rem;
        border:1px solid rgba(255,255,255,.07);}}
.review {{background:#F4F6FA; color:#18233A; border-radius:18px; padding:1.5rem 1.7rem;
          box-shadow:0 10px 30px rgba(0,0,0,.35); margin-bottom:1rem;}}
.review .stars {{color:#F5B301; font-size:1.9rem; letter-spacing:.1em;}}
.review .meta {{display:flex; gap:.6rem; flex-wrap:wrap; margin:.4rem 0 .9rem;}}
.pill {{display:inline-block; padding:.25rem .75rem; border-radius:999px; font-size:.85rem; font-weight:600;}}
.pill.green {{background:#DDF6E7; color:#137A3E;}}
.pill.grey {{background:#E3E7EF; color:#3B4660;}}
.review .text {{font-size:clamp(1.05rem,2vw,1.35rem); line-height:1.5; font-style:italic;}}
.question {{font-size:clamp(1.2rem,2.6vw,1.7rem); font-weight:700; text-align:center; margin:.6rem 0 .8rem;}}
.bar-row {{margin:.55rem 0;}}
.bar-label {{display:flex; justify-content:space-between; font-weight:600; margin-bottom:.25rem;}}
.bar-track {{background:rgba(255,255,255,.08); border-radius:10px; height:30px; overflow:hidden;}}
.bar-fill {{height:100%; border-radius:10px; transition:width .8s ease;}}
.stat-grid {{display:flex; flex-wrap:wrap; gap:1rem;}}
.stat {{flex:1 1 170px; background:#14284B; border-radius:16px; padding:1.1rem 1.2rem;
        border:1px solid rgba(255,255,255,.07);}}
.stat .num {{font-size:clamp(1.7rem,3.4vw,2.6rem); font-weight:800; line-height:1.1;}}
.stat .lbl {{color:{GREY}; font-size:.95rem;}}
.coral {{color:{CORAL};}} .green {{color:{GREEN};}} .muted {{color:{GREY};}}
.verdict {{border-left:6px solid {CORAL}; background:rgba(255,90,78,.12); border-radius:12px;
           padding:1rem 1.2rem; font-size:1.15rem; margin:.8rem 0;}}
.rec {{flex:1 1 240px; background:#14284B; border-radius:18px; padding:1.3rem; border-top:5px solid {CORAL};}}
.rec .n {{font-size:2.2rem; font-weight:800; color:{CORAL};}}
.rec .t {{font-size:1.25rem; font-weight:700; margin:.2rem 0 .4rem;}}
.quote {{font-size:clamp(1.6rem,4vw,3rem); font-weight:800; line-height:1.25; text-align:center; margin:12vh auto 2rem; max-width:950px;}}
.scale {{position:relative; height:16px; border-radius:8px; margin:.5rem 0 .2rem;
         background:linear-gradient(90deg,{CORAL},#F1C40F,{GREEN});}}
.scale .dot {{position:absolute; top:-6px; width:28px; height:28px; border-radius:50%; background:#fff;
              border:4px solid {NAVY}; transform:translateX(-50%);}}
div.stButton > button {{border-radius:12px; font-weight:700; padding:.7rem 1rem; font-size:1.05rem;}}
.what {{background:#14284B; border-radius:16px; padding:1rem 1.2rem; margin-top:1rem; border-left:6px solid {GREEN};
        font-size:1.05rem; line-height:1.5;}}
.what b.t {{font-size:1.2rem; color:#FFFFFF;}}
[data-testid="stImage"] img {{border-radius:14px;}}
</style>
""", unsafe_allow_html=True)

# Bigger, bolder and lighter text for the research slides (applied only on those screens).
RESEARCH_STYLE = f"""
<style>
.h2 {{font-size:clamp(1.9rem,4.2vw,3rem) !important;}}
.eyebrow {{font-size:1.05rem !important;}}
.card, .verdict {{font-size:1.4rem !important; line-height:1.45;}}
.card b, .verdict b {{color:#FFFFFF;}}
.bar-label {{font-size:1.35rem !important; font-weight:800 !important; color:#FFFFFF;}}
.bar-track {{height:38px !important;}}
.muted {{color:#D5DCE8 !important; font-weight:600;}}
.stat .num {{font-size:clamp(2.2rem,4.2vw,3.2rem) !important;}}
.stat .lbl {{color:#E3E8F1 !important; font-size:1.2rem !important; font-weight:700;}}
.rec .t {{font-size:1.55rem !important; color:#FFFFFF;}}
.rec .muted {{font-size:1.2rem !important; line-height:1.45;}}
.coral {{color:#FF7A70 !important;}} .green {{color:#4BE08A !important;}}
</style>
"""


def show(markup):
    st.markdown(markup, unsafe_allow_html=True)


def bar(label, value_text, pct, color):
    return (f'<div class="bar-row"><div class="bar-label"><span>{label}</span><span>{value_text}</span></div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{max(pct, 0.6):.1f}%;background:{color};"></div></div></div>')


def review_card(rnd):
    r = REVIEWS[rnd]
    stars = "★" * r["rating"] + "☆" * (5 - r["rating"])
    rec = ('<span class="pill green">✔ Recommends this product</span>' if r["recommended"]
           else '<span class="pill grey">Does not recommend</span>')
    show(f'<div class="review fade"><div class="stars">{stars}</div>'
         f'<div class="meta">{rec}<span class="pill grey">{html.escape(r["class_name"])}</span></div>'
         f'<div class="text">“{html.escape(r["text"])}”</div></div>')


def votes_block(game, rnd):
    c = game.counts(rnd)
    total = c["total"]
    if total == 0:
        show('<div class="card muted">No votes were received for this round.</div>')
        return
    sat = 100 * c["satisfied"] / total
    hid = 100 * c["hidden"] / total
    show('<div class="card fade"><b>Audience vote</b> '
         f'<span class="muted">({total} vote{"s" if total != 1 else ""})</span>'
         + bar("Genuinely satisfied", f"{sat:.0f}%", sat, GREEN)
         + bar("Hidden dissatisfaction", f"{hid:.0f}%", hid, CORAL) + '</div>')


def model_block(rnd):
    r = REVIEWS[rnd]
    pos = (r["rob_score"] + 1) / 2 * 100
    label = "Hidden dissatisfaction" if r["answer"] == "hidden" else "Genuinely satisfied"
    color = "coral" if r["answer"] == "hidden" else "green"
    show(f'<div class="card fade"><b>RoBERTa says:</b> <span class="{color}" style="font-size:1.4rem;font-weight:800;">'
         f'{label}</span><br><span class="muted">Text classified as <b>{r["rob_label"]}</b> · '
         f'sentiment score {r["rob_score"]:+.2f} on a scale from −1 to +1</span>'
         f'<div class="scale"><div class="dot" style="left:{pos:.1f}%"></div></div>'
         '<div style="display:flex;justify-content:space-between" class="muted"><span>−1 negative</span>'
         '<span>+1 positive</span></div>'
         + (f'<div style="margin-top:.6rem">Main complaint: <b>{html.escape(r["complaint"])}</b>. '
            f'The customer gave {r["rating"]} stars and recommended the product, yet the words are negative.</div></div>'
            if r["answer"] == "hidden" else
            f'<div style="margin-top:.6rem">Only <b>{html.escape(r["complaint"].lower())}</b>. The overall tone is '
            f'clearly positive, so the {r["rating"]} stars are real. Not every comment is a complaint.</div></div>'))


def comparison_text(game, rnd):
    c = game.counts(rnd)
    hidden = REVIEWS[rnd]["answer"] == "hidden"
    if c["total"] == 0:
        return ("RoBERTa flagged this review as hidden dissatisfaction." if hidden
                else "RoBERTa classified this customer as genuinely satisfied.")
    right = 100 * c[REVIEWS[rnd]["answer"]] / c["total"]
    if hidden:
        if right >= 50:
            return f"{right:.0f}% of the room agreed with RoBERTa and spotted the hidden dissatisfaction."
        return f"Only {right:.0f}% of the room spotted it. RoBERTa read past the five stars."
    if right >= 50:
        return f"{right:.0f}% of the room agreed with RoBERTa: this customer is genuinely happy."
    return (f"Only {right:.0f}% got it right. A small comment made the room suspicious, "
            "but RoBERTa read the whole text as positive.")


def score_rows(game):
    rows = []
    for rnd in range(N_ROUNDS):
        c = game.counts(rnd)
        pct = 100 * c[REVIEWS[rnd]["answer"]] / c["total"] if c["total"] else 0
        rows.append((rnd, pct, c["total"]))
    return rows


# ----------------------------------------------------------------------------- presenter stages
def p_welcome(game):
    left, right = st.columns([3, 2], gap="large")
    with left:
        show('<div class="fade"><div class="eyebrow">Omnichannel Retail · Group 01</div>'
             '<div class="title">THE HIDDEN DISSATISFACTION CHALLENGE</div>'
             '<div class="subtitle">Are 5 stars really 5 stars?</div></div>')
        show('<div class="card fade" style="margin-top:1.6rem">Three real customer reviews from our dataset. '
             'All of them come with a high rating and a recommendation.<br><br>'
             '<b>Your job:</b> decide whether each customer is <span class="green"><b>genuinely satisfied</b></span> '
             'or shows <span class="coral"><b>hidden dissatisfaction</b></span>. Then we compare you with our AI model.</div>')
        show('<div class="what fade"><b class="t">🤖 What is RoBERTa?</b><br>'
             'RoBERTa is an AI language model (a transformer neural network) pre-trained on millions of texts. '
             'Instead of counting positive or negative words, it reads the <b>whole sentence in context</b>, so it '
             'understands that <i>“I love the design, but it runs so small I had to return it”</i> is a complaint.<br>'
             'For each review it gives a sentiment score from <b class="coral">−1 (negative)</b> to '
             '<b class="green">+1 (positive)</b>.</div>')
    with right:
        url = public_url()
        show('<div class="question coral">SCAN TO JOIN THE CHALLENGE!</div>')
        if url:
            st.image(qr_png(url), width="stretch")
            show(f'<div style="text-align:center" class="muted">{html.escape(url)}</div>')
        else:
            st.warning("The QR code appears once the app runs on Render (or when APP_URL is set). "
                       "It is never generated for localhost.")

        @st.fragment(run_every=REFRESH)
        def live_count():
            show(f'<div style="text-align:center;font-size:1.3rem;margin-top:.6rem">'
                 f'<b>{game.snapshot()["participants"]}</b> <span class="muted">players joined</span></div>')
        live_count()
        if st.button("🔄 Start fresh for a new group (clear all votes)", width="stretch"):
            game.reset()
            st.rerun()


def p_round(game, rnd):
    show(f'<div class="eyebrow fade">Round {rnd + 1} of {N_ROUNDS}</div>')
    review_card(rnd)
    show('<div class="question">Do you think this customer is genuinely satisfied?</div>')
    if not game.snapshot()["revealed"][rnd]:
        @st.fragment(run_every=REFRESH)
        def live_votes():
            n = game.counts(rnd)["total"]
            show(f'<div style="text-align:center;font-size:1.4rem" class="fade">🗳️ <b>{n}</b> '
                 f'<span class="muted">vote{"s" if n != 1 else ""} received. Vote on your phone!</span></div>')
        live_votes()
    else:
        a, b = st.columns(2, gap="large")
        with a:
            votes_block(game, rnd)
        with b:
            model_block(rnd)
        show(f'<div class="verdict fade">{comparison_text(game, rnd)}</div>')


def p_score(game):
    show(RESEARCH_STYLE)
    show('<div class="eyebrow fade">Results</div><div class="h2 fade">How did the room do against RoBERTa?</div>')
    rows = "".join(bar(f"Round {r + 1} · {'Hidden dissatisfaction' if REVIEWS[r]['answer'] == 'hidden' else 'Genuinely satisfied'}",
                       f"{pct:.0f}% of {n} got it right", pct,
                       CORAL if REVIEWS[r]["answer"] == "hidden" else GREEN) for r, pct, n in score_rows(game))
    show(f'<div class="card fade">{rows}</div>')
    n_hidden = sum(1 for r in REVIEWS if r["answer"] == "hidden")
    show(f'<div class="verdict fade">All three customers gave <b>5 stars</b> and a <b>recommendation</b>. '
         f'RoBERTa found <b>{n_hidden} hidden dissatisfaction cases</b> and confirmed that the other customer is '
         '<b>genuinely satisfied</b>. A rating dashboard would see three identical happy customers.</div>')


def p_numbers(game):
    show(RESEARCH_STYLE)
    show('<div class="eyebrow fade">Our research</div><div class="h2 fade">From 23,486 reviews to 487 hidden cases</div>')
    steps = [("Original reviews", 23486, GREY), ("After cleaning (reviews with text)", 22641, GREY),
             ("Apparently loyal (4–5 stars + recommend)", 17261, GREEN), ("Hidden dissatisfaction", 487, CORAL)]
    funnel = "".join(bar(lbl, f"{v:,}", 100 * v / 23486, col) for lbl, v, col in steps)
    left, right = st.columns([3, 2], gap="large")
    with left:
        show(f'<div class="card fade">{funnel}</div>')
    with right:
        show('<div class="card fade"><b>Who finds the negative reviews?</b>'
             + bar("VADER (word lexicon)", "27%", 27, GREY)
             + bar("RoBERTa (transformer)", "75%", 75, CORAL)
             + '<div class="muted" style="margin-top:.5rem">Share of negative reviews detected</div></div>')
    show('<div class="verdict fade">A standard segmentation hides the problem: <b>485 of the 487</b> hidden cases '
         '<b>(99.6%)</b> fall inside the general <b>“satisfied”</b> cluster.</div>')


def p_segment(game):
    show(RESEARCH_STYLE)
    show('<div class="eyebrow fade">Key finding</div>'
         '<div class="h2 fade">A small segment holds almost all the hidden dissatisfaction</div>')
    show('<div class="card fade">'
         + bar("Share of apparently loyal reviews in the segment", "4.4%", 4.4, GREY)
         + bar("Share of all hidden dissatisfaction cases in the segment", "98%", 98, CORAL) + '</div>')
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.image(str(BASE / "assets" / "hidden_by_segment.png"), width="stretch")
        show('<div class="muted" style="text-align:center;font-size:1.05rem">Hidden dissatisfaction rate by '
             'customer segment (K-means, from our notebook). The dashed line is the 2.82% average.</div>')
    with right:
        stats = [("761", "reviews", ""), ("4.38 ★", "average rating", ""),
                 ("−0.31", "average sentiment", "coral"), ("62.7%", "hidden dissatisfaction rate", "coral"),
                 ("22.2×", "the average rate (risk lift)", "coral")]
        show('<div class="stat-grid fade">' + "".join(
            f'<div class="stat" style="flex:1 1 40%;padding:.8rem 1rem"><div class="num {c}">{n}</div>'
            f'<div class="lbl">{l}</div></div>'
            for n, l, c in stats) + '</div>')


def p_recommendations(game):
    show(RESEARCH_STYLE)
    show('<div class="eyebrow fade">What should the company do?</div><div class="h2 fade">Business recommendations</div>')
    recs = [("Early-warning alerts", "Score every new review with RoBERTa and flag 4–5-star reviews with negative "
             "text, so customer service can contact the customer and fix the problem."),
            ("Fix fit first", "Start with Dresses, Jeans, Pants and Outerwear: better size guides, real garment "
             "measurements and “runs small / runs large” labels."),
            ("Connect the channels", "Real-time stock across web and stores, back-in-stock alerts, order in store "
             "and return online orders in any store."),
            ("Tailor actions to each segment", "Ambassadors for high-feedback reviewers, a short survey for "
             "four-star fans, and the right channel for younger and older customers.")]
    show('<div class="stat-grid fade">' + "".join(
        f'<div class="rec"><div class="n">{i}</div><div class="t">{t}</div><div class="muted">{d}</div></div>'
        for i, (t, d) in enumerate(recs, 1)) + '</div>')


def p_closing(game):
    show(RESEARCH_STYLE)
    show('<div class="quote fade">“A five-star rating tells you what customers click.<br>'
         '<span class="coral">Their words tell you what they really feel.</span>”</div>'
         '<div style="text-align:center" class="muted fade">Thank you! · Omnichannel Retail · Group 01</div>')


PRESENTER_PAGES = {"welcome": p_welcome, "score": p_score, "numbers": p_numbers, "segment": p_segment,
                   "recommendations": p_recommendations, "closing": p_closing}


def presenter_view(game):
    snap = game.snapshot()
    name = STAGES[snap["stage"]]
    if name.startswith("round"):
        p_round(game, int(name[5:]))
    else:
        PRESENTER_PAGES[name](game)

    st.write("")
    st.divider()
    c1, c2, c3, c4 = st.columns([1, 1.4, 1, 3])
    if c1.button("◀ Back", width="stretch", disabled=snap["stage"] == 0):
        game.set_stage(snap["stage"] - 1)
        st.rerun()
    if name.startswith("round"):
        rnd = int(name[5:])
        if c2.button("Reveal answer", type="primary", width="stretch", disabled=snap["revealed"][rnd]):
            game.reveal(rnd)
            st.rerun()
    if c3.button("Next ▶", width="stretch", disabled=snap["stage"] == len(STAGES) - 1):
        game.set_stage(snap["stage"] + 1)
        st.rerun()
    with c4.popover("Presenter tools"):
        st.caption(f"Presentation #{snap['session']} · screen {snap['stage'] + 1} of {len(STAGES)} · "
                   f"{snap['participants']} players joined")
        if st.button("Reset game (clear all votes)"):
            game.reset()
            st.rerun()


# ----------------------------------------------------------------------------- audience (phones)
def audience_view(game, voter):
    @st.fragment(run_every=REFRESH)
    def screen():
        game.join(voter)  # re-register every refresh, so phones still open after a reset count again
        snap = game.snapshot()
        name = STAGES[snap["stage"]]
        show('<div class="eyebrow">The Hidden Dissatisfaction Challenge</div>')
        if name == "welcome":
            show('<div class="h2 fade">You\'re in! 🎉</div><div class="card fade">Round 1 starts in a moment. '
                 'Keep this page open: the review will appear here automatically.</div>')
            return
        if name.startswith("round"):
            rnd = int(name[5:])
            show(f'<div class="h2" style="font-size:1.4rem">Round {rnd + 1} of {N_ROUNDS}</div>')
            review_card(rnd)
            mine = game.my_vote(rnd, voter)
            if not snap["revealed"][rnd]:
                show('<div class="question">Do you think this customer is genuinely satisfied?</div>')
                a, b = st.columns(2)
                if a.button("😊 Genuinely Satisfied", key=f"s{rnd}", width="stretch",
                            type="primary" if mine == "satisfied" else "secondary"):
                    game.vote(rnd, voter, "satisfied")
                    st.rerun(scope="fragment")
                if b.button("😟 Hidden Dissatisfaction", key=f"h{rnd}", width="stretch",
                            type="primary" if mine == "hidden" else "secondary"):
                    game.vote(rnd, voter, "hidden")
                    st.rerun(scope="fragment")
                if mine:
                    nice = "Genuinely Satisfied" if mine == "satisfied" else "Hidden Dissatisfaction"
                    show(f'<div class="card" style="text-align:center">✔ Vote received: <b>{nice}</b><br>'
                         '<span class="muted">You can change it until the answer is revealed.</span></div>')
            else:
                if mine is None:
                    show('<div class="card">You did not vote in this round.</div>')
                elif mine == REVIEWS[rnd]["answer"]:
                    show('<div class="card" style="text-align:center;font-size:1.3rem">✅ <b>You got it right!</b></div>')
                else:
                    miss = ("RoBERTa saw something you missed." if REVIEWS[rnd]["answer"] == "hidden"
                            else "Not this time: this customer is genuinely happy.")
                    show(f'<div class="card" style="text-align:center;font-size:1.3rem">❌ <b>{miss}</b></div>')
                votes_block(game, rnd)
                model_block(rnd)
            return
        right = sum(1 for r in range(N_ROUNDS) if game.my_vote(r, voter) == REVIEWS[r]["answer"])
        show(f'<div class="h2 fade">Thanks for playing!</div><div class="stat-grid fade"><div class="stat">'
             f'<div class="num coral">{right} / {N_ROUNDS}</div><div class="lbl">rounds where you matched '
             f'RoBERTa</div></div></div>'
             '<div class="card fade" style="margin-top:1rem">👀 Look at the main screen for our research findings.</div>')
    screen()


# ----------------------------------------------------------------------------- entry point
game = get_game()
if "voter" not in st.session_state:
    st.session_state.voter = uuid.uuid4().hex
is_presenter = st.query_params.get("presenter") == PRESENTER_KEY
if is_presenter:
    presenter_view(game)
else:
    audience_view(game, st.session_state.voter)
