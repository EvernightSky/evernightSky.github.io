/* EvernightSky — small, dependency-free enhancements.
 * Everything here is optional: the pages read fine with JavaScript off.
 * 1. colour theme (defaults to the system preference)
 * 2. live Shanghai clock
 * 3. star field behind the hero
 * 4. scroll reveals
 * 5. the optional focus timer (kept as an optional enhancement)
 * 6. the front page logbook stages on narrow screens
 * 7. the copyright year and star-map hint text
 */
(function () {
  'use strict';

  var root = document.documentElement;
  var STORE_KEY = 'es-theme';
  var motionQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
  var lightQuery = window.matchMedia('(prefers-color-scheme: light)');

  function safe(fn) {
    try { fn(); } catch (err) { if (window.console && console.warn) console.warn('[EvernightSky] optional module:', err); }
  }

  /* ---------------------------------------------------------------
   * 1. Theme: follow the system until the visitor chooses otherwise.
   * ------------------------------------------------------------- */
  function storedTheme() {
    try {
      var value = window.localStorage.getItem(STORE_KEY);
      return value === 'light' || value === 'night' ? value : null;
    } catch (err) { return null; }
  }
  function currentTheme() {
    if (root.dataset.theme === 'light' || root.dataset.theme === 'night') return root.dataset.theme;
    return lightQuery.matches ? 'light' : 'night';
  }
  function syncThemeUi() {
    var theme = currentTheme();
    var label = theme === 'night' ? '切换到日间配色' : '切换到夜间配色';
    var buttons = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].setAttribute('aria-label', label);
      buttons[i].setAttribute('title', label);
    }
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', theme === 'night' ? '#070b15' : '#f2ecdf');
  }
  function applyTheme(next) {
    root.dataset.theme = next;
    try { window.localStorage.setItem(STORE_KEY, next); } catch (err) { /* private mode: the choice still applies for this page */ }
    syncThemeUi();
    try { window.dispatchEvent(new CustomEvent('es:theme')); } catch (err) { /* very old browsers */ }
  }
  function initTheme() {
    var buttons = document.querySelectorAll('[data-theme-toggle]');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].addEventListener('click', function () {
        applyTheme(currentTheme() === 'night' ? 'light' : 'night');
      });
    }
    var onSystemChange = function () {
      if (storedTheme()) return;
      syncThemeUi();
      try { window.dispatchEvent(new CustomEvent('es:theme')); } catch (err) {}
    };
    if (lightQuery.addEventListener) lightQuery.addEventListener('change', onSystemChange);
    else if (lightQuery.addListener) lightQuery.addListener(onSystemChange);
    syncThemeUi();
  }

  /* ---------------------------------------------------------------
   * 2. Shanghai clock — always Asia/Shanghai, wherever the reader is.
   * ------------------------------------------------------------- */
  function initClock() {
    var clocks = document.querySelectorAll('[data-sh-clock]');
    if (!clocks.length || !window.Intl || !Intl.DateTimeFormat) return;
    var formatter;
    try {
      formatter = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Asia/Shanghai', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23'
      });
    } catch (err) { return; }
    function tick() {
      var now = new Date();
      var text = formatter.format(now);
      var iso = now.toISOString();
      for (var i = 0; i < clocks.length; i++) {
        if (clocks[i].textContent !== text) {
          var clockNode = clocks[i].firstChild;
          if (clockNode && clockNode.nodeType === 3) clockNode.nodeValue = text;
          else clocks[i].textContent = text;
        }
        clocks[i].setAttribute('datetime', iso);
      }
    }
    tick();
    window.setInterval(tick, 1000);
  }

  /* ---------------------------------------------------------------
   * 3. Star field: a seeded scatter, gently twinkling (static if reduced).
   * ------------------------------------------------------------- */
  function initSky() {
    var canvas = document.querySelector('.atmosphere__stars');
    if (!canvas || !canvas.getContext) return;
    var ctx = canvas.getContext('2d');
    if (!ctx) return;
    var width = 0, height = 0, stars = [], frameId = 0, lastPainted = -1000, resizeId = 0;
    var palette = { ink: [239, 232, 216], accent: [242, 130, 88] };

    function toRgb(value, fallback) {
      var v = (value || '').trim();
      var m = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(v);
      if (!m) return fallback;
      var h = m[1];
      if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
      return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
    }
    function readPalette() {
      var cs = window.getComputedStyle(root);
      palette.ink = toRgb(cs.getPropertyValue('--ink'), palette.ink);
      palette.accent = toRgb(cs.getPropertyValue('--accent'), palette.accent);
    }
    // Deterministic PRNG (mulberry32) so the sky looks the same on every visit.
    function mulberry32(seed) {
      return function () {
        seed |= 0; seed = (seed + 0x6D2B79F5) | 0;
        var t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }
    function paintStars() {
      var rand = mulberry32(20261226);
      var count = Math.max(28, Math.min(170, Math.round((width * height) / 13500)));
      stars = [];
      for (var i = 0; i < count; i++) {
        var bright = rand();
        stars.push({
          x: rand() * width,
          y: rand() * height * 0.96,
          r: 0.45 + bright * bright * 1.35,
          base: 0.10 + rand() * 0.32,
          amp: 0.05 + rand() * 0.16,
          speed: 0.35 + rand() * 1.1,
          phase: rand() * Math.PI * 2,
          accent: rand() < 0.12
        });
      }
      // four slightly larger, four-point glints
      for (var j = 0; j < 4; j++) {
        stars.push({ glint: true, x: rand() * width, y: rand() * height * 0.62, r: 2.2 + rand() * 2.6, phase: rand() * Math.PI * 2, accent: j === 1 });
      }
    }
    function resize(cssWidth, cssHeight) {
      width = Math.max(1, Math.round(cssWidth));
      height = Math.max(1, Math.round(cssHeight));
      var dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      readPalette();
      paintStars();
      draw(0);
      start();
    }
    function rgba(rgb, alpha) {
      return 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',' + alpha.toFixed(3) + ')';
    }
    function draw(time) {
      if (!width || !height) return;
      ctx.clearRect(0, 0, width, height);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        var rgb = s.accent ? palette.accent : palette.ink;
        if (s.glint) {
          var pulse = 0.55 + 0.45 * Math.sin(time * 0.00042 + s.phase);
          var a = 0.34 * pulse + 0.1;
          ctx.strokeStyle = rgba(rgb, a);
          ctx.lineWidth = 0.9;
          var r = s.r * (0.8 + 0.25 * pulse);
          ctx.beginPath();
          ctx.moveTo(s.x - r, s.y); ctx.lineTo(s.x + r, s.y);
          ctx.moveTo(s.x, s.y - r); ctx.lineTo(s.x, s.y + r);
          ctx.stroke();
        } else {
          var tw = Math.sin(time * 0.001 * s.speed + s.phase);
          var alpha = Math.max(0.04, s.base + s.amp * tw);
          ctx.fillStyle = rgba(rgb, alpha);
          ctx.beginPath();
          ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
          ctx.fill();
        }
      }
    }
    function frame(now) {
      frameId = window.requestAnimationFrame(frame);
      if (document.hidden) return;
      if (now - lastPainted < 66) return;
      lastPainted = now;
      draw(now);
    }
    function start() {
      if (motionQuery.matches || !width) { if (width) draw(0); return; }
      if (!frameId) frameId = window.requestAnimationFrame(frame);
    }
    function stop() {
      if (frameId) window.cancelAnimationFrame(frameId);
      frameId = 0;
    }
    // Wait for layout instead of calling getBoundingClientRect() during boot.
    // A synchronous measure here forces a second full-page layout just after
    // the document loads, which delays interaction on phones.
    var observedWidth = 0, observedHeight = 0;
    function onResize(entries) {
      var rect = entries && entries.length ? entries[entries.length - 1].contentRect : null;
      if (!rect) return;
      var w = Math.round(rect.width), h = Math.round(rect.height);
      if (!w || !h || (w === observedWidth && h === observedHeight)) return;
      observedWidth = w; observedHeight = h;
      resize(w, h);
    }
    if ('ResizeObserver' in window) {
      new ResizeObserver(onResize).observe(canvas);
    } else {
      window.requestAnimationFrame(function () {
        onResize([{ contentRect: canvas.getBoundingClientRect() }]);
      });
      window.addEventListener('resize', function () {
        window.clearTimeout(resizeId);
        resizeId = window.setTimeout(function () {
          onResize([{ contentRect: canvas.getBoundingClientRect() }]);
        }, 160);
      });
    }
    var onMotion = function () {
      stop();
      if (motionQuery.matches) draw(0); else start();
    };
    if (motionQuery.addEventListener) motionQuery.addEventListener('change', onMotion);
    else if (motionQuery.addListener) motionQuery.addListener(onMotion);
    window.addEventListener('es:theme', function () {
      readPalette();
      if (motionQuery.matches) draw(0);
    });
    // If the visitor returns to a hidden tab, paint at once instead of waiting for the next tick.
    document.addEventListener('visibilitychange', function () { if (!document.hidden && motionQuery.matches) draw(0); });
  }

  /* ---------------------------------------------------------------
   * 4. Scroll reveals. Only hide things after JS is confirmed present.
   * ------------------------------------------------------------- */
  function initReveal() {
    var items = document.querySelectorAll('[data-reveal]');
    if (!items.length) return;
    function showAll() { for (var i = 0; i < items.length; i++) items[i].classList.add('is-visible'); }
    if (!('IntersectionObserver' in window) || motionQuery.matches) { showAll(); return; }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) { entry.target.classList.add('is-visible'); observer.unobserve(entry.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
    for (var i = 0; i < items.length; i++) observer.observe(items[i]);
    var onMotion = function () { if (motionQuery.matches) { observer.disconnect(); showAll(); } };
    if (motionQuery.addEventListener) motionQuery.addEventListener('change', onMotion);
    else if (motionQuery.addListener) motionQuery.addListener(onMotion);
  }

  /* ---------------------------------------------------------------
   * 5. The 25-minute timer used in Field Log 03.
   *    Remaining time is computed from a deadline, so hidden tabs and
   *    slow frames can never make it drift.
   * ------------------------------------------------------------- */
  function initTimer() {
    var timer = document.querySelector('[data-timer]');
    if (!timer) return;
    var timeEl = timer.querySelector('[data-timer-time]');
    var stateEl = timer.querySelector('[data-timer-state]');
    var toggleBtn = timer.querySelector('[data-timer-toggle]');
    var resetBtn = timer.querySelector('[data-timer-reset]');
    var ring = timer.querySelector('[data-timer-ring]');
    if (!timeEl || !stateEl || !toggleBtn || !resetBtn) return;

    var TOTAL = 25 * 60 * 1000;
    var remaining = TOTAL;
    var endAt = 0;
    var state = 'idle';
    var intervalId = 0;
    var radius = ring && ring.r && ring.r.baseVal ? ring.r.baseVal.value : 112;
    var circumference = 2 * Math.PI * radius;
    if (ring) {
      ring.style.strokeDasharray = circumference + ' ' + circumference;
      ring.style.strokeDashoffset = '0';
    }
    var labels = {
      idle: { button: '开始 25 分钟', status: '准备好了吗' },
      running: { button: '暂停', status: '正在计时' },
      paused: { button: '继续', status: '已暂停' },
      done: { button: '再来一轮', status: '这一轮结束了' }
    };
    function format(ms) {
      var secs = Math.max(0, Math.ceil(ms / 1000));
      var m = Math.floor(secs / 60);
      var s = secs % 60;
      return (m < 10 ? '0' : '') + m + ':' + (s < 10 ? '0' : '') + s;
    }
    function render() {
      timer.dataset.state = state;
      timeEl.textContent = format(remaining);
      if (toggleBtn.textContent !== labels[state].button) toggleBtn.textContent = labels[state].button;
      if (stateEl.textContent !== labels[state].status) stateEl.textContent = labels[state].status;
      if (ring) {
        var fraction = Math.max(0, Math.min(1, remaining / TOTAL));
        ring.style.strokeDashoffset = String(circumference * (1 - fraction));
        ring.style.opacity = fraction <= 0 ? '0' : '1';
      }
    }
    function stopInterval() { if (intervalId) { window.clearInterval(intervalId); intervalId = 0; } }
    function tick() {
      remaining = Math.max(0, endAt - Date.now());
      if (remaining <= 0) {
        remaining = 0; stopInterval(); state = 'done'; render();
      } else { render(); }
    }
    function start() {
      endAt = Date.now() + remaining;
      state = 'running';
      stopInterval();
      intervalId = window.setInterval(tick, 200);
      render();
    }
    toggleBtn.addEventListener('click', function () {
      if (state === 'running') {
        remaining = Math.max(0, endAt - Date.now());
        stopInterval(); state = 'paused'; render();
      } else if (state === 'idle' || state === 'paused') {
        start();
      } else if (state === 'done') {
        remaining = TOTAL; start();
      }
    });
    resetBtn.addEventListener('click', function () {
      stopInterval(); remaining = TOTAL; state = 'idle'; render();
    });
    document.addEventListener('visibilitychange', function () {
      if (!document.hidden && state === 'running') tick();
    });
    render();
  }

  /* ---------------------------------------------------------------
   * 6. The logbook stages. On narrow screens the front page becomes
   *    three tabs (the markup shows all three when JavaScript is off).
   * ------------------------------------------------------------- */
  function initStages() {
    var stages = Array.prototype.slice.call(document.querySelectorAll('[data-stage]'));
    if (!stages.length) return;
    var stageMap = {};
    var links = Array.prototype.slice.call(document.querySelectorAll('[data-stage-link]'));
    for (var i = 0; i < stages.length; i++) stageMap[stages[i].getAttribute('data-stage')] = stages[i];
    var narrow = window.matchMedia('(max-width: 1040px)');
    var current = 'info';
    var stageAliases = { download: 'work' };

    // Older #download links keep working; anything unknown falls back to the observer.
    function hashIdFrom(raw) {
      var value = raw || '';
      if (value.charAt(0) === '#') value = value.slice(1);
      try { value = decodeURIComponent(value); } catch (err) { /* keep the raw value */ }
      value = stageAliases[value] || value;
      return stageMap[value] ? value : null;
    }

    function apply(id) {
      current = id;
      for (var i = 0; i < stages.length; i++) {
        stages[i].classList.toggle('is-active', stages[i].getAttribute('data-stage') === id);
        // On the narrow tab view the other stages are display:none, so the
        // active section heading is the page's one visible level-one heading.
        var stageHeadings = stages[i].querySelectorAll('h2, h3');
        for (var k = 0; k < stageHeadings.length; k++) {
          var stageHeading = stageHeadings[k];
          if (narrow.matches && id !== 'info' && stages[i].getAttribute('data-stage') === id) {
            stageHeading.setAttribute('aria-level', stageHeading.tagName === 'H2' ? '1' : '2');
          } else stageHeading.removeAttribute('aria-level');
        }
      }
      for (var j = 0; j < links.length; j++) {
        if (links[j].getAttribute('data-stage-link') === id) links[j].setAttribute('aria-current', 'location');
        else links[j].removeAttribute('aria-current');
      }
    }
    function focusStageHeading(stage) {
      var heading = stage.querySelector('h1, h2, h3');
      if (heading) { heading.setAttribute('tabindex', '-1'); heading.focus({ preventScroll: true }); }
    }
    function showStage(id, push, focusHeading) {
      id = stageAliases[id] || id;
      if (!stageMap[id]) return;
      apply(id);
      var stage = stageMap[id];
      // A stage click is a real location change on both layouts: keep the
      // address bar shareable even though the wide three-column view shows
      // every stage. Do not add duplicate history entries for the same hash.
      if (push && window.location.hash !== '#' + id) {
        try { window.history.pushState(null, '', '#' + id); } catch (err) { window.location.hash = id; }
      }
      if (!narrow.matches) {
        // On the three-desk layout every section is already visible. An index
        // link or chart star still brings that column back to its start and
        // moves the reader's focus there instead of doing nothing.
        if (focusHeading) {
          stage.scrollTop = 0;
          focusStageHeading(stage);
        }
        return;
      }
      if (!focusHeading) return;
      focusStageHeading(stage);
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' });
    }

    var initial = hashIdFrom(window.location.hash);
    apply(initial || 'info');
    if (initial && narrow.matches) {
      window.requestAnimationFrame(function () {
        if (!narrow.matches) return;
        stageMap[initial].scrollIntoView({ block: 'start' });
        focusStageHeading(stageMap[initial]);
      });
    }

    document.addEventListener('click', function (event) {
      if (event.defaultPrevented || event.button !== 0) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      var link = event.target && event.target.closest ? event.target.closest('a[href^="#"]') : null;
      if (!link) return;
      var id = hashIdFrom(link.getAttribute('href'));
      if (!id) return;
      event.preventDefault();
      showStage(id, true, true);
    });
    function syncFromHash() {
      // The skip link (#main) is an ordinary page anchor, not a stage.
      if (window.location.hash === '#main') return;
      showStage(hashIdFrom(window.location.hash) || 'info', false, false);
    }
    window.addEventListener('hashchange', syncFromHash);
    window.addEventListener('popstate', syncFromHash);
    var onBreakpoint = function () { apply(current); };
    if (narrow.addEventListener) narrow.addEventListener('change', onBreakpoint);
    else if (narrow.addListener) narrow.addListener(onBreakpoint);
  }

  /* Keep the copyright year current without making the static markup depend on JS. */
  function initYear() {
    var nodes = document.querySelectorAll('[data-current-year]');
    var year = String(new Date().getFullYear());
    for (var i = 0; i < nodes.length; i++) {
      if (nodes[i].textContent !== year) nodes[i].textContent = year;
    }
  }

  /* Show what each star leads to while it is hovered or keyboard-focused. */
  function initChartHints() {
    var label = document.querySelector('.chart__cap-label');
    if (!label) return;
    var defaultHint = label.textContent;
    var stars = document.querySelectorAll('.chart__star[data-chart-hint]');
    var hovered = null, focused = null;
    function sync() {
      var star = focused || hovered;
      label.textContent = star ? (star.getAttribute('data-chart-hint') || defaultHint) : defaultHint;
    }
    for (var i = 0; i < stars.length; i++) {
      (function (star) {
        star.addEventListener('pointerenter', function () { hovered = star; sync(); });
        star.addEventListener('pointerleave', function () { if (hovered === star) hovered = null; sync(); });
        star.addEventListener('focus', function () { focused = star; sync(); });
        star.addEventListener('blur', function () { if (focused === star) focused = null; sync(); });
      })(stars[i]);
    }
  }

  safe(initTheme);
  safe(initClock);
  safe(initSky);
  safe(initReveal);
  safe(initTimer);
  safe(initStages);
  safe(initYear);
  safe(initChartHints);

  // Tells the inline load-fallback that the enhancement layer is alive.
  root.setAttribute('data-ready', 'true');
})();
