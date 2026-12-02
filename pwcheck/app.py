"""Password Strength Checker - Flask backend.

Loads the pre-trained LinearSVC model and TF-IDF vectorizer (no retraining)
and serves a small web UI plus a JSON endpoint for live feedback.
"""
import re
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request
from scipy.sparse import csr_matrix, hstack

BASE_DIR = Path(__file__).resolve().parent
MAX_LEN = 256  # trained data tops out around 220 characters

app = Flask(__name__)

model = joblib.load(BASE_DIR / "best_password_svm_model.joblib")
tfidf = joblib.load(BASE_DIR / "password_tfidf_vectorizer.joblib")

LABELS = {0: "Weak", 1: "Medium", 2: "Strong"}


# --------------------------------------------------------------------------
# IMPORTANT: identical to the training code, so feature dimensions match the
# model (15,000 TF-IDF features + 11 structural features = 15,011).
# --------------------------------------------------------------------------
def extract_pattern_features(series: pd.Series) -> csr_matrix:
    s = series.fillna("")
    length = s.str.len()
    has_upper = s.str.contains(r"[A-Z]", regex=True).astype(int)
    has_lower = s.str.contains(r"[a-z]", regex=True).astype(int)
    has_digit = s.str.contains(r"[0-9]", regex=True).astype(int)
    has_symbol = s.str.contains(r"[^A-Za-z0-9]", regex=True).astype(int)
    char_types = has_upper + has_lower + has_digit + has_symbol

    only_digits = s.str.fullmatch(r"[0-9]+").astype(int)
    only_letters = s.str.fullmatch(r"[A-Za-z]+").astype(int)
    has_year = s.str.contains(r"(19\d{2}|20\d{2})", regex=True).astype(int)
    has_seq_digits = s.str.contains(r"(012|123|234|345|456|567|678|789)", regex=True).astype(int)
    ends_with_digits = s.str.contains(r"[0-9]{2,}$", regex=True).astype(int)

    feats = np.column_stack([
        length, char_types, has_upper, has_lower, has_digit, has_symbol,
        only_digits, only_letters, has_year, has_seq_digits, ends_with_digits
    ])
    return csr_matrix(feats, dtype=np.float32)


def predict_level(pw: str) -> int:
    x = hstack([
        tfidf.transform([pw]),
        extract_pattern_features(pd.Series([pw])),
    ]).tocsr()
    return int(model.predict(x)[0])


# --------------------------------------------------------------------------
# Rule checks and tips (plain rules, shown next to the model's rating)
# --------------------------------------------------------------------------
CHECKS = [
    ("length", "12 or more characters",
     lambda p: len(p) >= 12,
     "Make it longer. 12+ characters is a good minimum, and a passphrase of 3-4 random words is even better."),
    ("case", "Upper and lower case letters",
     lambda p: bool(re.search(r"[A-Z]", p)) and bool(re.search(r"[a-z]", p)),
     "Mix upper and lower case letters, but not only at the start of a word."),
    ("digit", "At least one number",
     lambda p: bool(re.search(r"[0-9]", p)),
     "Add a number somewhere in the middle, not just at the end."),
    ("symbol", "At least one symbol",
     lambda p: bool(re.search(r"[^A-Za-z0-9]", p)),
     "Add a symbol such as ! ? # or a space between words."),
    ("year", "No year like 1999 or 2024",
     lambda p: not re.search(r"(19\d{2}|20\d{2})", p),
     "Remove birth years and recent years. They are among the first things guessed."),
    ("sequence", "No runs like 123 or 456",
     lambda p: not re.search(r"(012|123|234|345|456|567|678|789)", p),
     "Avoid number runs such as 123 or 456."),
]

GENERAL_TIP = ("Avoid names, phone numbers and common words, and use a different "
               "password for every account.")


def build_feedback(pw: str, level: int) -> dict:
    checks = [{"id": cid, "label": label, "ok": bool(fn(pw))} for cid, label, fn, _ in CHECKS]
    tips = [tip for (_, _, fn, tip) in CHECKS if not fn(pw)]
    if level < 2:
        if not tips:
            tips.append("The rules above are met, but the pattern is still common. "
                        "Try less predictable words or a longer passphrase.")
        tips.append(GENERAL_TIP)
    else:
        tips = tips[:2] or ["Nice. Keep it unique and store it in a password manager."]
    return {"checks": checks, "tips": tips}


# --------------------------------------------------------------------------
# Routes
# --------------------------------------------------------------------------
@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/check")
def check():
    data = request.get_json(silent=True) or {}
    pw = data.get("password", "")
    if not isinstance(pw, str):
        return jsonify(error="password must be a string"), 400
    if pw == "":
        return jsonify(level=None, label=None, checks=[], tips=[])
    if len(pw) > MAX_LEN:
        return jsonify(error=f"Password is longer than {MAX_LEN} characters."), 400

    level = predict_level(pw)
    return jsonify(level=level, label=LABELS.get(level, str(level)), **build_feedback(pw, level))


if __name__ == "__main__":
    # Passwords are never logged or stored. debug is off by default.
    app.run(host="127.0.0.1", port=5000, debug=False)
