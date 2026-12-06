/* B-Art 618 · site behaviour (no dependencies) */
(function () {
  'use strict';
  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var PHI = (1 + Math.sqrt(5)) / 2;
  var GOLDEN_ANGLE = Math.PI * (3 - Math.sqrt(5)); // ≈ 137.5°

  /* ---------- header + menu ---------- */
  var header = document.querySelector('[data-header]');
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 30); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  var toggle = document.querySelector('[data-menu]');
  if (toggle) {
    var setMenu = function (open) {
      document.body.classList.toggle('menu-open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      document.body.style.overflow = open ? 'hidden' : '';
    };
    toggle.addEventListener('click', function () { setMenu(!document.body.classList.contains('menu-open')); });
    document.querySelectorAll('.nav-links a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }

  /* ---------- reveal on scroll ---------- */
  document.querySelectorAll('.hero .reveal').forEach(function (el, i) {
    el.style.setProperty('--d', (0.15 + i * 0.12) + 's');
    requestAnimationFrame(function () { el.classList.add('in'); });
  });
  var reveals = document.querySelectorAll('.reveal:not(.in), .why-visual');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        var sibs = el.parentElement ? Array.prototype.filter.call(el.parentElement.children, function (c) { return c.classList.contains('reveal'); }) : [];
        var idx = sibs.indexOf(el);
        if (idx > 0) el.style.setProperty('--d', Math.min(idx, 6) * 0.08 + 's');
        el.classList.add('in');
        io.unobserve(el);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }

  /* ---------- 1.618 counter ---------- */
  var counter = document.querySelector('[data-count]');
  if (counter && 'IntersectionObserver' in window && !reduce) {
    var target = parseFloat(counter.getAttribute('data-count'));
    counter.textContent = '0.000';
    new IntersectionObserver(function (entries, obs) {
      if (!entries[0].isIntersecting) return;
      obs.disconnect();
      var t0 = performance.now(), dur = 2600;
      (function tick(now) {
        var k = Math.min(1, (now - t0) / dur);
        var e = 1 - Math.pow(1 - k, 4);
        counter.textContent = (target * e).toFixed(3);
        if (k < 1) requestAnimationFrame(tick);
      })(t0);
    }, { threshold: 0.4 }).observe(counter);
  }

  /* ---------- phyllotaxis hero canvas ---------- */
  document.querySelectorAll('canvas[data-phyllo]').forEach(function (cv) {
    var ctx = cv.getContext('2d');
    if (!ctx) return;
    var density = parseFloat(cv.getAttribute('data-density') || '1');
    var w = 0, h = 0, dpr = 1, running = false, raf = 0, t = 0;
    var mx = 0, my = 0, tx = 0, ty = 0;

    function size() {
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      var r = cv.getBoundingClientRect();
      w = r.width; h = r.height;
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }

    function draw() {
      ctx.clearRect(0, 0, w, h);
      var cx = w / 2 + mx * 24, cy = h * 0.46 + my * 18;
      var R = Math.max(w * 0.5, h * 0.62) * density;
      var c = w < 700 ? 7.5 : 10.5;
      var n = Math.min(2600, Math.round((R / c) * (R / c)));
      var rot = t * 0.00006;
      var breath = 1 + Math.sin(t * 0.0005) * 0.025;

      // golden-ratio rings (after the Bio Arc Harmonizer)
      ctx.lineWidth = 1;
      var r0 = Math.min(w, h) * 0.42 * breath;
      for (var k = 0; k < 9; k++) {
        var rr = r0 / Math.pow(PHI, k * 0.5);
        ctx.strokeStyle = 'rgba(201,164,92,' + (0.16 - k * 0.012) + ')';
        ctx.beginPath();
        var gap = 0.18 + (k % 2) * 0.1;
        var start = rot * (k % 2 ? -3 : 3) + k;
        ctx.arc(cx, cy, rr, start + gap, start + Math.PI * 2 - gap);
        ctx.stroke();
      }

      // phyllotaxis seed field
      for (var i = 1; i < n; i++) {
        var a = i * GOLDEN_ANGLE + rot;
        var r = c * Math.sqrt(i) * breath;
        var x = cx + r * Math.cos(a), y = cy + r * Math.sin(a);
        if (x < -10 || x > w + 10 || y < -10 || y > h + 10) continue;
        var f = i / n;
        var s = 0.5 + f * 2.1;
        var tw = 0.6 + 0.4 * Math.sin(t * 0.0012 + i * 0.37);
        // quiet behind the headline, brightest mid-field, fading at the rim
        var alpha = (Math.min(1, f * 3.2) * (1 - Math.pow(f, 3)) * 0.62 + 0.04) * tw;
        ctx.fillStyle = i % 13 === 0 ? 'rgba(255,240,205,' + alpha + ')' : 'rgba(201,164,92,' + alpha * 0.8 + ')';
        ctx.beginPath();
        ctx.arc(x, y, s, 0, 6.2832);
        ctx.fill();
      }
    }

    function loop(now) {
      t = now;
      mx += (tx - mx) * 0.04; my += (ty - my) * 0.04;
      draw();
      if (running) raf = requestAnimationFrame(loop);
    }

    size();
    if (reduce) { t = 4000; draw(); }
    window.addEventListener('resize', function () { size(); if (reduce || !running) draw(); });
    if (!reduce) {
      window.addEventListener('pointermove', function (e) {
        tx = (e.clientX / window.innerWidth - 0.5) * 2;
        ty = (e.clientY / window.innerHeight - 0.5) * 2;
      }, { passive: true });
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (entries) {
          var vis = entries[0].isIntersecting;
          if (vis && !running) { running = true; raf = requestAnimationFrame(loop); }
          if (!vis && running) { running = false; cancelAnimationFrame(raf); }
        }).observe(cv);
      } else { running = true; raf = requestAnimationFrame(loop); }
      document.addEventListener('visibilitychange', function () {
        if (document.hidden) { running = false; cancelAnimationFrame(raf); }
        else if (!running) { running = true; raf = requestAnimationFrame(loop); }
      });
    }
  });

  /* ---------- shop filter + sort ---------- */
  var grid = document.querySelector('[data-grid]');
  if (grid) {
    var chips = document.querySelectorAll('[data-filter]');
    var sortSel = document.querySelector('[data-sort]');
    var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));
    var intros = document.querySelectorAll('[data-intro]');

    var apply = function (cat, push) {
      var valid = Array.prototype.some.call(chips, function (c) { return c.getAttribute('data-filter') === cat; });
      if (!valid) cat = 'all';
      chips.forEach(function (c) {
        var on = c.getAttribute('data-filter') === cat;
        c.classList.toggle('is-active', on);
        c.setAttribute('aria-pressed', String(on));
      });
      cards.forEach(function (card) {
        var show = cat === 'all' || card.getAttribute('data-cat') === cat;
        card.classList.toggle('is-hidden', !show);
        if (show) card.classList.add('in');
      });
      intros.forEach(function (el) { el.hidden = el.getAttribute('data-intro') !== cat; });
      if (push) history.replaceState(null, '', cat === 'all' ? location.pathname : '#' + cat);
    };

    var sortCards = function (mode) {
      var sorted = cards.slice().sort(function (a, b) {
        if (mode === 'asc') return a.dataset.price - b.dataset.price;
        if (mode === 'desc') return b.dataset.price - a.dataset.price;
        return a.dataset.order - b.dataset.order;
      });
      sorted.forEach(function (c) { grid.appendChild(c); });
    };

    chips.forEach(function (c) { c.addEventListener('click', function () { apply(c.getAttribute('data-filter'), true); }); });
    if (sortSel) sortSel.addEventListener('change', function () { sortCards(sortSel.value); });
    window.addEventListener('hashchange', function () { apply(location.hash.slice(1), false); });
    apply(location.hash.slice(1) || 'all', false);
  }

  /* ---------- product gallery ---------- */
  document.querySelectorAll('[data-gallery]').forEach(function (g) {
    var slides = g.querySelectorAll('.slide');
    var thumbs = g.querySelectorAll('.thumb');
    var cur = g.querySelector('[data-current]');
    var i = 0;
    if (slides.length < 2) return;
    function go(n) {
      i = (n + slides.length) % slides.length;
      slides.forEach(function (s, k) { s.classList.toggle('is-active', k === i); });
      thumbs.forEach(function (t, k) { t.classList.toggle('is-active', k === i); });
      if (cur) cur.textContent = i + 1;
      if (thumbs[i] && thumbs[i].scrollIntoView) {
        var strip = thumbs[i].parentElement;
        strip.scrollTo({ left: thumbs[i].offsetLeft - strip.clientWidth / 2 + thumbs[i].clientWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
      }
    }
    thumbs.forEach(function (t) { t.addEventListener('click', function () { go(+t.getAttribute('data-go')); }); });
    var prev = g.querySelector('[data-prev]'), next = g.querySelector('[data-next]');
    if (prev) prev.addEventListener('click', function () { go(i - 1); });
    if (next) next.addEventListener('click', function () { go(i + 1); });
    g.setAttribute('tabindex', '0');
    g.setAttribute('aria-roledescription', 'carousel');
    g.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(i - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(i + 1); }
    });
    var stage = g.querySelector('.stage'), x0 = null;
    stage.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) go(i + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  });

  /* ---------- mobile buy bar ---------- */
  var buyBtn = document.querySelector('[data-buy]');
  var buybar = document.querySelector('[data-buybar]');
  if (buyBtn && buybar && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      var e = entries[0];
      var past = !e.isIntersecting && e.boundingClientRect.top < 0;
      buybar.classList.toggle('show', past);
      buybar.setAttribute('aria-hidden', String(!past));
      var link = buybar.querySelector('a');
      if (link) link.tabIndex = past ? 0 : -1;
    }).observe(buyBtn);
  }

  /* ---------- newsletter (only rendered when an endpoint is configured) ---------- */
  var form = document.querySelector('[data-join]');
  if (form && window.fetch) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var msg = form.querySelector('.join-msg');
      var btn = form.querySelector('button');
      btn.disabled = true;
      fetch(form.action, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          form.reset();
          msg.textContent = "Thank you, you're on the list.";
        })
        .catch(function () { msg.textContent = 'Something went wrong. Please try again in a moment.'; })
        .then(function () { btn.disabled = false; });
    });
  }
})();
