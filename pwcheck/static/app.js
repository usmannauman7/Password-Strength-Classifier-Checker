(() => {
  const MAX_PINS = 32;
  const input = document.getElementById("pw");
  const toggle = document.getElementById("toggle");
  const pins = document.getElementById("pins");
  const badge = document.getElementById("badge");
  const verdict = document.getElementById("verdict");
  const errorBox = document.getElementById("error");
  const detail = document.getElementById("detail");
  const checksEl = document.getElementById("checks");
  const tipsEl = document.getElementById("tips");
  const tipsTitle = document.getElementById("tips-title");

  const VERDICTS = {
    0: "This one is easy to guess. See the tips below.",
    1: "Better, but it can still be improved.",
    2: "Hard to guess. Keep it unique to this account.",
  };

  let timer = null;
  let requestId = 0;

  // show / hide
  toggle.addEventListener("click", () => {
    const show = input.type === "password";
    input.type = show ? "text" : "password";
    toggle.textContent = show ? "Hide" : "Show";
    toggle.setAttribute("aria-pressed", String(show));
    input.focus();
  });

  // pin height by character type
  function pinHeight(ch) {
    if (/[a-z]/.test(ch)) return 34;
    if (/[0-9]/.test(ch)) return 52;
    if (/[A-Z]/.test(ch)) return 68;
    return 92;
  }

  function drawPins(pw, level) {
    pins.dataset.level = level === null ? "" : String(level);
    pins.replaceChildren();
    const chars = Array.from(pw);
    chars.slice(0, MAX_PINS).forEach((ch) => {
      const pin = document.createElement("span");
      pin.className = "pin";
      pin.style.setProperty("--h", pinHeight(ch) + "%");
      pins.appendChild(pin);
    });
    if (chars.length > MAX_PINS) {
      const more = document.createElement("span");
      more.className = "pin-more";
      more.textContent = "+" + (chars.length - MAX_PINS);
      pins.appendChild(more);
    }
  }

  function reset() {
    drawPins("", null);
    badge.dataset.level = "none";
    badge.textContent = "Waiting for input";
    verdict.textContent = "Start typing to see the rating.";
    errorBox.hidden = true;
    detail.hidden = true;
  }

  function render(data, pw) {
    errorBox.hidden = true;
    drawPins(pw, data.level);
    badge.dataset.level = String(data.level);
    badge.textContent = data.label;
    verdict.textContent = VERDICTS[data.level] || "";

    checksEl.replaceChildren();
    data.checks.forEach((c) => {
      const li = document.createElement("li");
      li.className = c.ok ? "ok" : "no";
      const mark = document.createElement("span");
      mark.className = "mark";
      mark.setAttribute("aria-hidden", "true");
      mark.textContent = c.ok ? "\u2713" : "\u2715";
      const text = document.createElement("span");
      text.textContent = c.label + (c.ok ? " (met)" : " (missing)");
      li.append(mark, text);
      checksEl.appendChild(li);
    });

    tipsTitle.textContent = data.level === 2 ? "Keep in mind" : "How to improve it";
    tipsEl.replaceChildren();
    data.tips.forEach((t) => {
      const li = document.createElement("li");
      li.textContent = t;
      tipsEl.appendChild(li);
    });
    detail.hidden = false;
  }

  async function check(pw) {
    const id = ++requestId;
    try {
      const res = await fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: pw }),
      });
      const data = await res.json();
      if (id !== requestId) return; // a newer keystroke already replaced this request
      if (!res.ok) throw new Error(data.error || "Request failed");
      render(data, pw);
    } catch (err) {
      if (id !== requestId) return;
      errorBox.textContent = err.message || "Could not check the password. Is the server running?";
      errorBox.hidden = false;
    }
  }

  input.addEventListener("input", () => {
    clearTimeout(timer);
    const pw = input.value;
    if (!pw) {
      requestId++;
      reset();
      return;
    }
    drawPins(pw, pins.dataset.level === "" ? null : Number(pins.dataset.level));
    timer = setTimeout(() => check(pw), 200);
  });

  reset();
})();
