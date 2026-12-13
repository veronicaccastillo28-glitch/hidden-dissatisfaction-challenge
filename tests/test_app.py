"""Run from the presentation_app folder:  python -m pytest tests -q   (or: python tests/test_app.py)"""
import os
import sys
import threading
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))
os.chdir(APP_DIR)

from streamlit.testing.v1 import AppTest  # noqa: E402

from game_state import GameState  # noqa: E402

APP = str(APP_DIR / "app.py")
KEY = "group01"


def all_text(at):
    return " ".join(m.value for m in at.markdown) + " " + " ".join(w.value for w in at.warning)


def press(at, label):
    for b in at.button:
        if b.label == label:
            b.click().run()
            return at
    raise AssertionError(f"button {label!r} not found; have {[b.label for b in at.button]}")


# --------------------------------------------------------------------------- unit tests
def test_game_state_votes_and_reveal():
    g = GameState(3, 9)
    assert g.vote(0, "a", "hidden") and g.vote(0, "b", "satisfied") and g.vote(0, "a", "satisfied")
    assert g.counts(0) == {"satisfied": 2, "hidden": 0, "total": 2}  # "a" changed its vote
    assert not g.vote(0, "c", "maybe")  # invalid choice rejected
    g.reveal(0)
    assert not g.vote(0, "c", "hidden")  # no voting after reveal
    g.set_stage(99)
    assert g.snapshot()["stage"] == 8  # clamped
    g.reset()
    assert g.counts(0)["total"] == 0 and g.snapshot()["stage"] == 0


def test_game_state_concurrent_votes():
    g = GameState(1, 2)
    threads = [threading.Thread(target=g.vote, args=(0, f"v{i}", "hidden")) for i in range(200)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert g.counts(0)["hidden"] == 200


# --------------------------------------------------------------------------- app tests
def presenter(reset=True):
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["presenter"] = KEY
    at.run()
    if reset:
        press(at, "Reset game (clear all votes)")
    return at


def phone():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_full_game_flow_shared_between_sessions():
    os.environ.pop("APP_URL", None)
    os.environ.pop("RENDER_EXTERNAL_URL", None)
    p = presenter()
    assert not p.exception
    txt = all_text(p)
    assert "THE HIDDEN DISSATISFACTION CHALLENGE" in txt and "SCAN TO JOIN THE CHALLENGE!" in txt
    assert "never generated for localhost" in txt  # no QR with localhost

    phones = [phone() for _ in range(3)]
    assert all("You're in!" in all_text(ph) for ph in phones)

    press(p, "Next ▶")  # -> round 1
    assert "Round 1 of 3" in all_text(p)
    assert "RoBERTa says" not in all_text(p)  # answer hidden before reveal

    # phones see the same round and vote: 2 hidden, 1 satisfied
    for ph, label in zip(phones, ["😟 Hidden Dissatisfaction", "😟 Hidden Dissatisfaction", "😊 Genuinely Satisfied"]):
        ph.run()
        assert "Round 1 of 3" in all_text(ph)
        press(ph, label)
        assert "Vote received" in all_text(ph)

    p.run()
    assert "<b>3</b>" in all_text(p) and "votes received" in all_text(p)
    press(p, "Reveal answer")
    txt = all_text(p)
    assert "RoBERTa says" in txt and "67%" in txt and "33%" in txt
    assert "67% of the room agreed with RoBERTa" in txt

    phones[0].run()
    assert "You got it right!" in all_text(phones[0])
    phones[2].run()
    assert "RoBERTa saw something you missed" in all_text(phones[2])
    # voting is closed after reveal
    assert not any(b.label.startswith("😟") for b in phones[0].button)

    # rounds 2 and 3, then the rest of the presentation
    for rnd, label in ((2, "😟 Hidden Dissatisfaction"), (3, "😊 Genuinely Satisfied")):
        press(p, "Next ▶")
        assert f"Round {rnd} of 3" in all_text(p)
        phones[0].run()
        press(phones[0], label)
        phones[1].run()
        press(phones[1], "😟 Hidden Dissatisfaction")
        press(p, "Reveal answer")
        assert "RoBERTa says" in all_text(p)
    # round 3 is the genuinely positive review
    txt = all_text(p)
    assert "Genuinely satisfied" in txt and "+0.97" in txt and "this customer is genuinely happy" in txt.lower() \
        or "Only 50% got it right" in txt
    phones[1].run()
    assert "this customer is genuinely happy" in all_text(phones[1])

    expected = ["How did the room do against RoBERTa?", "From 23,486 reviews to 487 hidden cases",
                "A small segment holds almost all the hidden dissatisfaction", "Business recommendations",
                "Their words tell you what they really feel."]
    for title in expected:
        press(p, "Next ▶")
        assert title in all_text(p), title
        assert not p.exception
    numbers_ok = ["22,641", "17,261", "487", "75%", "27%", "485 of the 487", "4.4%", "98%", "761", "4.38",
                  "−0.31", "62.7%", "22.2×"]
    # walk back through the findings to check the key figures are present
    seen = ""
    for _ in range(4):
        press(p, "◀ Back")
        seen += all_text(p)
    for n in numbers_ok:
        assert n in seen, n

    phones[0].run()
    assert "3 / 3" in all_text(phones[0])  # phone 0 spotted all three
    phones[1].run()
    assert "2 / 3" in all_text(phones[1])  # right in rounds 1-2, wrong in round 3


def test_segment_slide_has_the_chart():
    assert (APP_DIR / "assets" / "hidden_by_segment.png").exists()
    p = presenter()
    for _ in range(6):
        press(p, "Next ▶")
    assert "A small segment holds" in all_text(p)
    assert not p.exception, p.exception
    assert "dashed line is the 2.82% average" in all_text(p)


def test_unit_reset_clears_players_and_counts_sessions():
    g = GameState(3, 9)
    g.join("a"); g.vote(0, "a", "hidden"); g.reveal(0); g.set_stage(5)
    first = g.snapshot()["session"]
    g.reset()
    s = g.snapshot()
    assert s == {"stage": 0, "revealed": [False] * 3, "participants": 0, "session": first + 1}
    assert g.counts(0)["total"] == 0 and g.my_vote(0, "a") is None
    assert g.vote(0, "a", "satisfied")  # voting is open again for the new group


def test_second_group_starts_with_no_votes():
    # --- group 1 plays round 1
    p = presenter()
    old_phones = [phone() for _ in range(2)]
    press(p, "Next ▶")
    for ph in old_phones:
        ph.run()
        press(ph, "😟 Hidden Dissatisfaction")
    press(p, "Reveal answer")
    assert "2 votes" in all_text(p)
    # --- presenter goes back to the welcome screen and starts fresh for group 2
    press(p, "◀ Back")
    press(p, "🔄 Start fresh for a new group (clear all votes)")
    assert "SCAN TO JOIN THE CHALLENGE!" in all_text(p)
    assert "<b>0</b>" in all_text(p)  # nobody joined yet
    new_phone = phone()
    p.run()
    assert "<b>1</b>" in all_text(p) and "players joined" in all_text(p)
    press(p, "Next ▶")
    assert "RoBERTa says" not in all_text(p)  # round 1 is hidden again
    assert "<b>0</b>" in all_text(p) and "votes received" in all_text(p)
    new_phone.run()
    assert any(b.label == "😟 Hidden Dissatisfaction" for b in new_phone.button)  # voting is open again
    assert "Vote received" not in all_text(new_phone)
    press(new_phone, "😊 Genuinely Satisfied")
    press(p, "Reveal answer")
    assert "1 vote)" in all_text(p) and "100%" in all_text(p)  # only group 2's single vote counts


def test_wrong_presenter_key_gets_audience_view():
    at = AppTest.from_file(APP, default_timeout=30)
    at.query_params["presenter"] = "wrong"
    at.run()
    assert not any(b.label == "Next ▶" for b in at.button)


def test_qr_uses_public_url():
    import cv2
    import numpy as np
    url = "https://hidden-dissatisfaction-challenge.onrender.com"
    os.environ["RENDER_EXTERNAL_URL"] = url
    try:
        p = presenter()
        assert not p.exception
        assert url in all_text(p) and "never generated for localhost" not in all_text(p)
        # load the app's own helper functions (no Streamlit page rendering) and decode the QR it produces
        src = (APP_DIR / "app.py").read_text(encoding="utf-8")
        head = src.split("# ----------------------------------------------------------------------------- styling")[0]
        head = (head.replace("st.set_page_config(", "dict(")
                .replace("@st.cache_resource", "").replace("@st.cache_data", ""))
        ns = {"__file__": str(APP_DIR / "app.py")}
        exec(head, ns)
        assert ns["public_url"]() == url
        img = cv2.imdecode(np.frombuffer(ns["qr_png"](url), np.uint8), cv2.IMREAD_GRAYSCALE)
        data, _, _ = cv2.QRCodeDetector().detectAndDecode(img)
        assert data == url, data
        os.environ["RENDER_EXTERNAL_URL"] = "http://localhost:8501"
        assert ns["public_url"]() is None  # never a localhost QR
    finally:
        os.environ.pop("RENDER_EXTERNAL_URL", None)


if __name__ == "__main__":
    import traceback
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print("PASS", name)
            except Exception:
                failed += 1
                print("FAIL", name)
                traceback.print_exc()
    print("FAILED" if failed else "ALL PASSED", failed)
