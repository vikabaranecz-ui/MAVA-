/* MAVA Surface — interactions (no dependencies) */
(() => {
  const M = window.MAVA || { i18n: {}, products: [], max: 5 };
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const productBySlug = Object.fromEntries(M.products.map((p) => [p.s, p]));

  /* ── header ─────────────────────────────────────────────── */
  const header = $('[data-header]');
  const hero = $('[data-hero]');
  let lastY = scrollY;
  const onScrollHeader = () => {
    const y = scrollY;
    const heroEnd = hero ? hero.offsetHeight - header.offsetHeight - 10 : 0;
    header.classList.toggle('is-solid', !hero || y > heroEnd);
    const menuOpen = document.body.classList.contains('menu-open');
    header.classList.toggle('is-hidden', !menuOpen && y > 500 && y > lastY + 2);
    if (y < lastY - 2 || y < 500) header.classList.remove('is-hidden');
    lastY = y;
  };
  addEventListener('scroll', onScrollHeader, { passive: true });
  onScrollHeader();

  /* ── mobile menu ────────────────────────────────────────── */
  const burger = $('[data-burger]');
  const menu = $('[data-mobile-menu]');
  const setMenu = (open) => {
    burger.setAttribute('aria-expanded', open);
    menu.hidden = !open;
    document.body.classList.toggle('menu-open', open);
  };
  burger?.addEventListener('click', () => setMenu(burger.getAttribute('aria-expanded') !== 'true'));
  menu?.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && document.body.classList.contains('menu-open')) setMenu(false); });

  /* ── reveal on scroll ───────────────────────────────────── */
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  $$('.reveal, .layers-visual').forEach((el) => io.observe(el));

  /* ── hero: slideshow + raking light ─────────────────────── */
  if (hero) {
    const slides = $$('.hero__slide', hero);
    const cap = $('[data-hero-caption]', hero);
    let idx = 0;
    if (slides.length > 1 && !reduced) {
      setInterval(() => {
        if (document.hidden) return;
        slides[idx].classList.remove('is-active');
        idx = (idx + 1) % slides.length;
        const s = slides[idx];
        const im = $('img', s);
        im.style.animation = 'none'; void im.offsetWidth; im.style.animation = '';
        s.classList.add('is-active');
        if (cap) { cap.href = s.dataset.href; $('span', cap).textContent = s.dataset.name; }
      }, 6500);
    }
    const light = $('[data-light]', hero);
    if (light && matchMedia('(pointer: fine)').matches) {
      hero.addEventListener('pointermove', (e) => {
        const r = hero.getBoundingClientRect();
        light.style.setProperty('--mx', `${((e.clientX - r.left) / r.width) * 100}%`);
        light.style.setProperty('--my', `${((e.clientY - r.top) / r.height) * 100}%`);
      });
    }
  }

  /* ── flexible panel (3D bend) ───────────────────────────── */
  const stage = $('[data-flex]');
  if (stage) {
    const N = 32;
    const rig = document.createElement('div');
    rig.className = 'rig';
    const slices = Array.from({ length: N }, () => { const d = document.createElement('div'); d.className = 'slice'; rig.appendChild(d); return d; });
    stage.appendChild(rig);
    const shadow = document.createElement('div'); shadow.className = 'flex-shadow'; stage.appendChild(shadow);
    const range = $('[data-flex-range]');
    const deg = $('[data-flex-deg]');
    const tex = stage.dataset.texture;
    const MAX = 300; // degrees at full bend
    let W = 0, H = 0, sw = 0, k = 0;

    const layout = () => {
      W = Math.min(stage.clientWidth * 0.8, 600);
      H = Math.min(stage.clientHeight * 0.82, W * 0.72);
      sw = W / N;
      slices.forEach((s, i) => {
        s.style.width = `${sw + 0.8}px`;
        s.style.height = `${H}px`;
        s.style.top = `${-H / 2}px`;
        s.style.backgroundImage = `url(${tex})`;
        s.style.backgroundSize = `${W}px ${W}px`;
        s.style.backgroundPosition = `${-i * sw}px ${-(W - H) / 2}px`;
      });
      render();
    };
    const render = () => {
      const A = (k * MAX * Math.PI) / 180;
      const d = A / N;
      let minX = Infinity, maxX = -Infinity, zSum = 0;
      const pos = slices.map((_, i) => {
        const c = i + 0.5 - N / 2;
        if (d < 1e-4) return { x: c * sw, z: 0, a: 0 };
        const R = sw / d, a = c * d;
        return { x: R * Math.sin(a), z: R * (1 - Math.cos(a)), a };
      });
      pos.forEach((p) => { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); zSum += p.z; });
      const zMid = zSum / N;
      slices.forEach((s, i) => {
        const p = pos[i];
        const shade = clamp(0.62 * (1 - Math.cos(p.a)) + 0.18 * Math.max(0, Math.sin(p.a)), 0, 0.85);
        s.style.transform = `translate3d(${p.x - sw / 2}px,0,${zMid * 0.6 - p.z}px) rotateY(${p.a}rad)`;
        s.style.setProperty('--shade', shade.toFixed(3));
      });
      shadow.style.width = `${Math.max(30, maxX - minX) * 0.95}px`;
      if (deg) deg.textContent = `${Math.round(k * MAX)}°`;
    };
    const fromScroll = () => {
      const r = stage.getBoundingClientRect();
      const p = clamp(1 - (r.top + r.height / 2) / innerHeight); // 0 when centre at bottom, 1 at top
      const e = clamp((p - 0.2) / 0.5);
      k = e * e * (3 - 2 * e);
      if (range) range.value = Math.round(k * 100);
      render();
    };
    range?.addEventListener('input', () => { k = range.value / 100; render(); });
    let ticking = false;
    if (!reduced) addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(() => { fromScroll(); ticking = false; }); } }, { passive: true });
    else { k = 0.55; if (range) range.value = 55; }
    new ResizeObserver(layout).observe(stage);
    layout();
    if (!reduced) fromScroll();
  }

  /* ── sample selection (localStorage) ────────────────────── */
  const KEY = 'mava-samples';
  let mem = [];
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return mem; } };
  const write = (arr) => { mem = arr; try { localStorage.setItem(KEY, JSON.stringify(arr)); } catch {} };
  const toast = $('[data-toast]');
  let toastTimer;
  const showToast = (html) => {
    if (!toast) return;
    toast.innerHTML = html;
    toast.classList.add('is-on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('is-on'), 3400);
  };

  const sync = (bump = false) => {
    const list = read().filter((s) => productBySlug[s]);
    $$('[data-sample]').forEach((b) => {
      const on = list.includes(b.dataset.sample);
      b.setAttribute('aria-pressed', on);
      const txt = $('[data-sample-text]', b);
      if (txt) txt.textContent = on ? b.dataset.sampleLabelRemove : b.dataset.sampleLabelAdd;
    });
    $$('[data-sample-count]').forEach((c) => {
      c.textContent = list.length;
      if (bump && c.classList.contains('count')) { c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); }
    });
    const tray = $('[data-tray]');
    if (tray) {
      tray.innerHTML = list.map((s) => {
        const p = productBySlug[s];
        return `<li class="tray-item"><img src="${p.i}" alt=""><a href="${p.u}">${p.n}</a><button type="button" data-remove="${s}" aria-label="${M.i18n.remove} ${p.n}">✕</button></li>`;
      }).join('');
      $('[data-tray-empty]').hidden = list.length > 0;
      $('[data-samples-input]').value = list.map((s) => productBySlug[s].n).join(', ');
    }
  };

  const toggle = (slug) => {
    const list = read();
    const p = productBySlug[slug];
    if (list.includes(slug)) {
      write(list.filter((s) => s !== slug));
      showToast(`<span>${p.n} — ${M.i18n.removed}</span>`);
    } else if (list.length >= M.max) {
      showToast(`<span>${M.i18n.max.replace('{n}', M.max)}</span><a href="${M.contact}">${M.i18n.view}</a>`);
      return;
    } else {
      write([...list, slug]);
      showToast(`<img src="${p.i}" alt=""><span>${p.n} ${M.i18n.added}</span><a href="${M.contact}">${M.i18n.view}</a>`);
    }
    sync(true);
  };

  document.addEventListener('click', (e) => {
    const b = e.target.closest('[data-sample]');
    if (b) { e.preventDefault(); toggle(b.dataset.sample); return; }
    const r = e.target.closest('[data-remove]');
    if (r) { write(read().filter((s) => s !== r.dataset.remove)); sync(true); }
  });
  addEventListener('storage', (e) => { if (e.key === KEY) sync(); });
  sync();

  /* ── catalogue filters ──────────────────────────────────── */
  const catalog = $('[data-catalog]');
  if (catalog) {
    const state = { family: 'all', tone: 'all' };
    const count = $('[data-count]');
    const apply = () => {
      let n = 0;
      $$('.card', catalog).forEach((c) => {
        const show = (state.family === 'all' || c.dataset.family === state.family) && (state.tone === 'all' || c.dataset.tone === state.tone);
        const was = !c.classList.contains('is-hidden');
        c.classList.toggle('is-hidden', !show);
        c.classList.add('is-in');
        if (show && !was) { c.classList.remove('is-entering'); void c.offsetWidth; c.classList.add('is-entering'); }
        if (show) n++;
      });
      if (count) count.textContent = n;
      $$('[data-filter]').forEach((ch) => {
        const on = state[ch.dataset.filter] === ch.dataset.value;
        ch.classList.toggle('is-active', on);
        ch.setAttribute('aria-pressed', on);
      });
      $$('[data-family-jump]').forEach((f) => f.classList.toggle('is-active', state.family === f.dataset.familyJump));
    };
    $$('[data-filter]').forEach((ch) => ch.addEventListener('click', () => { state[ch.dataset.filter] = ch.dataset.value; apply(); }));
    $$('[data-family-jump]').forEach((f) => f.addEventListener('click', () => {
      state.family = state.family === f.dataset.familyJump ? 'all' : f.dataset.familyJump;
      apply();
      $('#catalogus').scrollIntoView({ behavior: reduced ? 'auto' : 'smooth' });
    }));
    const q = new URLSearchParams(location.search);
    if (q.get('collection')) { state.family = q.get('collection'); apply(); }
  }

  /* ── product viewer: zoom + light ───────────────────────── */
  const viewer = $('[data-viewer]');
  if (viewer) {
    const setPos = (e) => {
      const r = viewer.getBoundingClientRect();
      viewer.style.setProperty('--zx', `${clamp((e.clientX - r.left) / r.width) * 100}%`);
      viewer.style.setProperty('--zy', `${clamp((e.clientY - r.top) / r.height) * 100}%`);
    };
    viewer.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') viewer.classList.add('is-zooming'); });
    viewer.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse') viewer.classList.remove('is-zooming'); });
    viewer.addEventListener('pointermove', setPos);
    viewer.addEventListener('click', (e) => { if (e.pointerType !== 'mouse') { setPos(e); viewer.classList.toggle('is-zooming'); } });
    $$('[data-thumb]').forEach((t) => t.addEventListener('click', () => {
      $$('[data-thumb]').forEach((x) => x.classList.toggle('is-active', x === t));
      viewer.style.setProperty('--img', `url(${t.dataset.thumb})`);
      const im = $('.viewer__img', viewer);
      im.srcset = ''; im.src = t.dataset.thumb;
    }));
  }

  /* ── quote / samples form ───────────────────────────────── */
  const form = $('[data-form]');
  if (form) {
    const status = $('[data-form-status]');
    const q = new URLSearchParams(location.search);
    const pre = q.get('product');
    if (pre && productBySlug[pre]) {
      const msg = form.elements.message;
      if (!msg.value) msg.value = `${productBySlug[pre].n}\n`;
    }
    // prefill from calculator / advice links: ?area=24&topic=quote|advice
    const area = parseFloat(q.get('area'));
    if (area > 0 && form.elements.area && !form.elements.area.value) form.elements.area.value = Math.round(area);
    const reqBoxes = form.querySelectorAll('input[name="request"]');
    const topicIdx = { quote: 1, advice: 2 }[q.get('topic')];
    if (topicIdx !== undefined && reqBoxes[topicIdx]) reqBoxes[topicIdx].checked = true;
    const setStatus = (kind) => {
      status.textContent = status.dataset[kind];
      status.className = `form-status ${kind === 'error' ? 'is-err' : 'is-ok'}`;
    };
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      let ok = true;
      ['name', 'email'].forEach((n) => {
        const el = form.elements[n];
        const bad = !el.value.trim() || (n === 'email' && !/^\S+@\S+\.\S+$/.test(el.value));
        el.closest('.field').classList.toggle('is-invalid', bad);
        if (bad && ok) { el.focus(); ok = false; }
      });
      const priv = form.elements.privacy;
      priv.closest('.check').classList.toggle('is-invalid', !priv.checked);
      if (!priv.checked) ok = false;
      if (!ok) return;
      if (form.elements._gotcha.value) return;

      const fd = new FormData(form);
      const requests = fd.getAll('request').join(', ');
      if (M.endpoint) {
        try {
          const res = await fetch(M.endpoint, { method: 'POST', body: fd, headers: { Accept: 'application/json' } });
          if (!res.ok) throw new Error(res.status);
          setStatus('success'); form.reset(); write([]); sync();
        } catch { setStatus('error'); }
        return;
      }
      const lines = [
        `${requests}`, '',
        `Naam / Nom: ${fd.get('name')}`, `Bedrijf / Société: ${fd.get('company')}`, `E-mail: ${fd.get('email')}`, `Tel: ${fd.get('phone')}`,
        `Profiel / Profil: ${fd.get('role')}`, `Land / Pays: ${fd.get('country')}`, `Project / Projet: ${fd.get('project')}`, `m²: ${fd.get('area')}`,
        `Stalen / Échantillons: ${fd.get('samples') || '-'}`, `Adres / Adresse: ${fd.get('address')}`, '', `${fd.get('message')}`,
      ];
      location.href = `mailto:${M.email}?subject=${encodeURIComponent(`MAVA Surface — ${requests} — ${fd.get('name')}`)}&body=${encodeURIComponent(lines.join('\n'))}`;
      setStatus('mailto');
    });
    form.addEventListener('input', (e) => e.target.closest('.field, .check')?.classList.remove('is-invalid'));
  }

  /* ── lightbox for photo tiles ───────────────────────────── */
  const lb = $('[data-lightbox]');
  if (lb && $('[data-lb]')) {
    const lbImg = $('[data-lb-img]', lb), lbCap = $('[data-lb-cap]', lb), lbLink = $('[data-lb-link]', lb);
    let items = [], cur = 0;
    const show = (i) => {
      cur = (i + items.length) % items.length;
      const b = items[cur];
      lbImg.src = b.dataset.lb; lbImg.alt = b.dataset.caption;
      lbCap.textContent = b.dataset.caption + (b.dataset.product ? ` — ${b.dataset.product}` : '');
      lbLink.hidden = !b.dataset.href;
      if (b.dataset.href) lbLink.href = b.dataset.href;
    };
    document.addEventListener('click', (e) => {
      const b = e.target.closest('[data-lb]');
      if (!b) return;
      const scope = b.closest('[data-gallery]') || b.closest('.flex-photos') || document;
      items = $$('[data-lb]', scope).filter((x) => !x.closest('.is-hidden'));
      show(items.indexOf(b));
      lb.showModal();
    });
    $('[data-lb-close]', lb).addEventListener('click', () => lb.close());
    $('[data-lb-prev]', lb).addEventListener('click', () => show(cur - 1));
    $('[data-lb-next]', lb).addEventListener('click', () => show(cur + 1));
    lb.addEventListener('click', (e) => { if (e.target === lb) lb.close(); });
    lb.addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') show(cur - 1); if (e.key === 'ArrowRight') show(cur + 1); });
  }

  /* ── inspiration filter ─────────────────────────────────── */
  const inspGrid = $('[data-insp-grid]');
  if (inspGrid) {
    $$('[data-insp]').forEach((ch) => ch.addEventListener('click', () => {
      const v = ch.dataset.insp;
      $$('[data-insp]').forEach((x) => { x.classList.toggle('is-active', x === ch); x.setAttribute('aria-pressed', x === ch); });
      $$('.shot', inspGrid).forEach((f) => { f.classList.toggle('is-hidden', v !== 'all' && f.dataset.cat !== v); f.classList.add('is-in'); });
    }));
  }

  /* ── cookie consent + analytics events ─────────────────── */
  const track = (name, params = {}) => { if (typeof window.gtag === 'function') window.gtag('event', name, params); };
  const banner = $('[data-consent]');
  if (banner) {
    let choice = null;
    try { choice = localStorage.getItem('mava-consent'); } catch {}
    if (!choice) banner.hidden = false;
    $$('[data-consent-choice]', banner).forEach((b) => b.addEventListener('click', () => {
      const v = b.dataset.consentChoice;
      try { localStorage.setItem('mava-consent', v); } catch {}
      if (typeof window.gtag === 'function') window.gtag('consent', 'update', { analytics_storage: v });
      banner.hidden = true;
    }));
    $$('[data-consent-open]').forEach((b) => b.addEventListener('click', () => { banner.hidden = false; }));
  }
  // samples chosen, quote requests, email/phone clicks
  document.addEventListener('click', (e) => {
    const s = e.target.closest('[data-sample]');
    if (s) track('sample_toggle', { item_id: s.dataset.sample, selected: s.getAttribute('aria-pressed') === 'true' });
    const a = e.target.closest('a[href^="mailto:"], a[href^="tel:"]');
    if (a) track(a.href.startsWith('mailto:') ? 'contact_email' : 'contact_phone');
  });
  $('[data-form]')?.addEventListener('submit', () => {
    const f = $('[data-form]');
    if (f.elements.name.value.trim() && f.elements.privacy.checked) track('generate_lead', { samples: f.elements.samples?.value || '' });
  });

  /* ── panel calculator ───────────────────────────────────── */
  const calc = $('[data-calc]');
  if (calc) {
    const PANEL_M2 = 0.72, KG_M2 = 4.5;
    const fmt = new Intl.NumberFormat(document.documentElement.lang, { maximumFractionDigits: 1 });
    const run = () => {
      const area = Math.max(0, parseFloat(calc.elements.area.value.replace(',', '.')) || 0);
      const waste = parseFloat(calc.elements.waste.value) / 100;
      const panels = Math.ceil((area * (1 + waste)) / PANEL_M2);
      const m2 = panels * PANEL_M2;
      $('[data-calc-panels]', calc).textContent = panels;
      $('[data-calc-m2]', calc).textContent = fmt.format(m2);
      $('[data-calc-kg]', calc).textContent = `±${Math.round(m2 * KG_M2)}`;
      const cta = $('[data-calc-cta]', calc);
      cta.href = `${calc.dataset.contact}?topic=quote${area ? `&area=${Math.round(area)}` : ''}`;
    };
    calc.addEventListener('input', run);
    run();
  }

  /* ── misc ───────────────────────────────────────────────── */
  $$('[data-year]').forEach((y) => (y.textContent = new Date().getFullYear()));
})();
