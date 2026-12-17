/* Zarrin Dasturxon — umumiy JavaScript */
(function () {
  "use strict";

  const $ = (sel, root) => (root || document).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

  /* ---------- Toast xabarlar ---------- */
  function toast(message, level) {
    const stack = $("#toastStack");
    if (!stack) return;
    const el = document.createElement("div");
    el.className = "toast-item " + (level || "success");
    el.textContent = message;
    stack.appendChild(el);
    setTimeout(function () {
      el.classList.add("out");
      setTimeout(function () { el.remove(); }, 400);
    }, 4200);
  }
  window.showToast = toast;

  // Django messages -> toast
  $$(".js-flash").forEach(function (node, i) {
    setTimeout(function () { toast(node.textContent.trim(), node.dataset.level); }, 200 + i * 250);
  });

  /* ---------- Navbar soyasi ---------- */
  const nav = $(".site-nav");
  if (nav) {
    const onScroll = function () { nav.classList.toggle("scrolled", window.scrollY > 10); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- Sahifa elementlarining paydo bo'lishi ---------- */
  const reveals = $$(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          io.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    reveals.forEach(function (el, i) {
      el.style.transitionDelay = (i % 3) * 90 + "ms";
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) { el.classList.add("in"); });
  }

  /* ---------- Tugmalardagi to'lqin (ripple) effekti ---------- */
  document.addEventListener("click", function (e) {
    const btn = e.target.closest(".btn-gold, .btn-green");
    if (!btn) return;
    const rect = btn.getBoundingClientRect();
    const size = Math.max(rect.width, rect.height);
    const span = document.createElement("span");
    span.className = "ripple";
    span.style.width = span.style.height = size + "px";
    span.style.left = e.clientX - rect.left - size / 2 + "px";
    span.style.top = e.clientY - rect.top - size / 2 + "px";
    if (getComputedStyle(btn).position === "static") btn.style.position = "relative";
    btn.appendChild(span);
    setTimeout(function () { span.remove(); }, 650);
  });

  /* ---------- Raqamlar sanog'i ---------- */
  $$("[data-count]").forEach(function (el) {
    const target = parseFloat(el.dataset.count);
    if (isNaN(target)) return;
    const decimals = parseInt(el.dataset.decimals || "0", 10);
    const start = performance.now();
    const duration = 1200;
    (function tick(now) {
      const p = Math.min(1, (now - start) / duration);
      el.textContent = (target * (1 - Math.pow(1 - p, 3))).toFixed(decimals);
      if (p < 1) requestAnimationFrame(tick);
    })(start);
  });

  /* ---------- Savat belgisi ---------- */
  function updateCartCount(count) {
    $$(".cart-badge").forEach(function (b) {
      b.textContent = count;
      b.classList.remove("bump");
      void b.offsetWidth;
      b.classList.add("bump");
    });
  }

  /* ---------- Savatga qo'shish (AJAX) ---------- */
  document.addEventListener("submit", function (e) {
    const form = e.target.closest(".js-add-to-cart");
    if (!form || !window.fetch) return;
    e.preventDefault();
    const btn = form.querySelector("button[type=submit]");
    if (btn) btn.disabled = true;
    fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin"
    })
      .then(function (r) { if (!r.ok) throw new Error("http"); return r.json(); })
      .then(function (data) {
        updateCartCount(data.count);
        toast(data.message, "success");
        if (btn) { btn.classList.add("pulse"); setTimeout(function () { btn.classList.remove("pulse"); }, 600); }
      })
      .catch(function () { form.classList.remove("js-add-to-cart"); form.submit(); })
      .finally(function () { if (btn) btn.disabled = false; });
  });

  /* ---------- Savat sahifasi: miqdorni o'zgartirish ---------- */
  function postForm(form, extra) {
    const body = new FormData(form);
    Object.keys(extra || {}).forEach(function (k) { body.set(k, extra[k]); });
    return fetch(form.action, {
      method: "POST", body: body, credentials: "same-origin",
      headers: { "X-Requested-With": "XMLHttpRequest" }
    }).then(function (r) { if (!r.ok) throw new Error("http"); return r.json(); });
  }

  function applyCartResponse(row, data) {
    updateCartCount(data.count);
    const total = $("#cartTotal"), total2 = $("#cartTotal2");
    if (total) total.textContent = data.total;
    if (total2) total2.textContent = data.total;
    if (data.removed) {
      row.classList.add("removing");
      setTimeout(function () {
        row.remove();
        if (!$(".cart-row")) window.location.reload();
      }, 300);
    } else {
      const sub = $(".js-subtotal", row);
      if (sub) sub.textContent = data.subtotal;
      const input = $("input[name=quantity]", row);
      if (input) input.value = data.quantity;
    }
  }

  document.addEventListener("click", function (e) {
    const btn = e.target.closest("[data-qty]");
    if (!btn || !window.fetch) return;
    const form = btn.closest(".qty-form");
    const row = btn.closest(".cart-row");
    if (!form || !row) return;
    e.preventDefault();
    const input = $("input[name=quantity]", form);
    const max = parseInt(input.max || "20", 10);
    let q = parseInt(input.value, 10) || 1;
    q = btn.dataset.qty === "+" ? Math.min(max, q + 1) : q - 1;
    postForm(form, { quantity: q }).then(function (d) { applyCartResponse(row, d); })
      .catch(function () { input.value = q; form.submit(); });
  });

  document.addEventListener("change", function (e) {
    const input = e.target.closest(".qty-form input[name=quantity]");
    if (!input || !window.fetch) return;
    const form = input.closest(".qty-form"), row = input.closest(".cart-row");
    const q = Math.max(0, parseInt(input.value, 10) || 1);
    postForm(form, { quantity: q }).then(function (d) { applyCartResponse(row, d); })
      .catch(function () { form.submit(); });
  });

  document.addEventListener("submit", function (e) {
    const form = e.target.closest(".js-remove-item");
    if (!form || !window.fetch) return;
    e.preventDefault();
    const row = form.closest(".cart-row");
    postForm(form).then(function (d) { applyCartResponse(row, d); }).catch(function () { form.submit(); });
  });

  /* ---------- Tasdiqlash oynalari ---------- */
  document.addEventListener("submit", function (e) {
    const form = e.target.closest("[data-confirm]");
    if (form && !window.confirm(form.dataset.confirm)) e.preventDefault();
  });

  /* ---------- Buyurtma holatini avtomatik kuzatish ---------- */
  const tracker = $("[data-status-url]");
  if (tracker && window.fetch) {
    const current = tracker.dataset.current;
    const done = ["delivered", "cancelled"];
    if (done.indexOf(current) === -1) {
      const timer = setInterval(function () {
        fetch(tracker.dataset.statusUrl, { credentials: "same-origin" })
          .then(function (r) { return r.json(); })
          .then(function (d) {
            if (d.status !== current) {
              clearInterval(timer);
              toast("Buyurtma holati yangilandi: " + d.label, "success");
              setTimeout(function () { window.location.reload(); }, 1200);
            }
          })
          .catch(function () {});
      }, 8000);
    }
  }

  /* ---------- Onlayn yordamchi ---------- */
  const fab = $("#chatFab"), box = $("#chatBox");
  if (fab && box) {
    const body = $("#chatBody"), form = $("#chatForm"), input = $("#chatInput"), chips = $("#chatChips");
    const url = box.dataset.url;
    let greeted = false;

    function addMsg(text, who, links) {
      const m = document.createElement("div");
      m.className = "msg " + who;
      m.textContent = text;
      (links || []).forEach(function (l) {
        const a = document.createElement("a");
        a.href = l.url; a.className = "msg-link"; a.textContent = l.label;
        m.appendChild(document.createElement("br")); m.appendChild(a);
      });
      body.appendChild(m);
      body.scrollTop = body.scrollHeight;
      return m;
    }

    function setChips(list) {
      chips.innerHTML = "";
      (list || []).forEach(function (text) {
        const b = document.createElement("button");
        b.type = "button"; b.textContent = text;
        b.addEventListener("click", function () { ask(text); });
        chips.appendChild(b);
      });
    }

    function ask(text) {
      addMsg(text, "me");
      const typing = document.createElement("div");
      typing.className = "msg bot typing";
      typing.innerHTML = "<span></span><span></span><span></span>";
      body.appendChild(typing);
      body.scrollTop = body.scrollHeight;
      fetch(url + "?q=" + encodeURIComponent(text), { credentials: "same-origin" })
        .then(function (r) { return r.json(); })
        .then(function (d) {
          setTimeout(function () {
            typing.remove();
            addMsg(d.reply, "bot", d.links);
            setChips(d.suggestions);
          }, 350);
        })
        .catch(function () { typing.remove(); addMsg("Kechirasiz, hozir javob bera olmayman. Keyinroq urinib ko'ring.", "bot"); });
    }

    function toggle(open) {
      box.classList.toggle("open", open);
      if (open && !greeted) {
        greeted = true;
        addMsg("Assalomu alaykum! Men onlayn yordamchiman. Menyu, buyurtma, to'lov yoki yetkazib berish haqida so'rang.", "bot");
        setChips(["Eng mashhur taomlar", "Buyurtma qanday beriladi?", "To'lov usullari", "Ish vaqti"]);
      }
      if (open) input.focus();
    }

    fab.addEventListener("click", function () { toggle(!box.classList.contains("open")); });
    $("#chatClose").addEventListener("click", function () { toggle(false); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = "";
      ask(text);
    });
  }
})();
