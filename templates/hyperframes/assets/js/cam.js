/* infographic-long — camera rig + effects (window.IL.Cam, window.IL.Fx). All tweens are fromTo (seek-safe).
 * Every shot is built as three nested layers so moves never fight:  .whip > .shake > .cam  (see build_project.py)
 *   IL.Cam.creep(tl, camSel, t0, dur, from={x,y,s}, to={x,y,s})   continuous push/pan; x,y = px offset, s = scale
 *   IL.Cam.punch(tl, camSel, t, to={x,y,s})                        instant reframe (counts as a cut)
 *   IL.Cam.focus(tl, camSel, t, px, py, s, dur=0)                  centre point (px,py) of the 1920x1080 set at scale s
 *   IL.Cam.whipOut(tl, whipSel, tEnd)   5 frames: rotate -13deg, scale 1.45, blur 18px   (power3.in), ends at tEnd
 *   IL.Cam.whipIn(tl, whipSel, t0)      6 frames: from +11deg, 1.38, blur 16px -> crisp   (power4.out)
 *   IL.Cam.transOut(tl, whipSel, tEnd, style) / transIn(tl, whipSel, t0, style)   whip | slide | rise | zoom_through |
 *                                                                  pull_back | dip | iris | wipe (references/variety_menu.json)
 *   IL.Cam.shake(tl, shakeSel, t, amp=8, frames=4)                 sign-flipping micro shake
 *   IL.Cam.pushThrough(tl, camSel, t0, dur, px, py)                scale-through into an object (8-12 f)
 *   IL.Fx.count(tl, sel, t0, dur, from, to, {prefix, suffix, decimals, commas})   number counts up (seek-safe onUpdate)
 *   IL.Fx.pulse(tl, sel, t0, t1, period=0.8, s=1.06)               breathing scale for icons
 *   IL.Fx.ambient(tl, rootSel, dur)                                 set drift (.amb), smoke (.smoke), LEDs; every shot
 *   IL.Fx.blinkLeds(tl, rootSel, t0, t1)                           blinking LEDs (class .led) in sets/props
 */
(function () {
  const IL = (window.IL = window.IL || {});
  const F = 1 / 30;
  const T = (o) => ({ x: o.x || 0, y: o.y || 0, scale: o.s || 1 });
  const Cam = {
    creep(tl, sel, t0, dur, from = {}, to = {}) {
      tl.fromTo(sel, T(from), Object.assign(T(to), { duration: dur, ease: 'none', immediateRender: true }), t0);
    },
    punch(tl, sel, t, to = {}) { tl.set(sel, T(to), t); },
    focus(tl, sel, t, px, py, s = 1, dur = 0) {
      const to = { x: (960 - px) * s, y: (540 - py) * s, scale: s };
      if (dur > 0) tl.to(sel, Object.assign(to, { duration: dur, ease: 'power2.inOut' }), t); else tl.set(sel, to, t);
    },
    whipOut(tl, sel, tEnd) {
      tl.fromTo(sel, { rotation: 0, scale: 1, filter: 'blur(0px)' }, { rotation: -13, scale: 1.45, filter: 'blur(18px)', duration: 5 * F, ease: 'power3.in', immediateRender: false }, tEnd - 5 * F);
    },
    whipIn(tl, sel, t0 = 0) {
      tl.fromTo(sel, { rotation: 11, scale: 1.38, filter: 'blur(16px)' }, { rotation: 0, scale: 1, filter: 'blur(0px)', duration: 6 * F, ease: 'power4.out', immediateRender: true }, t0);
    },
    // out = last frames of the leaving shot, in = first frames of the next. Moves stay inside the scale bleed (no empty edges).
    transOut(tl, sel, tEnd, style = 'whip') {
      if (style === 'whip') return Cam.whipOut(tl, sel, tEnd);
      const S = {
        slide: [{ x: 0, scale: 1, filter: 'blur(0px)' }, { x: -280, scale: 1.32, filter: 'blur(14px)' }, 6, 'power3.in'],
        rise: [{ y: 0, scale: 1, filter: 'blur(0px)' }, { y: -165, scale: 1.34, filter: 'blur(14px)' }, 6, 'power3.in'],
        zoom_through: [{ scale: 1, filter: 'blur(0px)' }, { scale: 2.6, filter: 'blur(10px)' }, 7, 'power3.in'],
        pull_back: [{ scale: 1, filter: 'blur(0px)' }, { scale: 1.12, filter: 'blur(8px)' }, 5, 'power2.in'],
        dip: [{ filter: 'brightness(1)' }, { filter: 'brightness(0.12)' }, 8, 'sine.in'],
        iris: [{ clipPath: 'circle(76% at 50% 50%)' }, { clipPath: 'circle(3% at 50% 50%)' }, 8, 'power2.in'],
        wipe: [{ clipPath: 'inset(0% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 92%)' }, 7, 'power2.in'],
      }[style];
      if (S) tl.fromTo(sel, S[0], Object.assign({}, S[1], { duration: S[2] * F, ease: S[3], immediateRender: false }), tEnd - S[2] * F);
    },
    transIn(tl, sel, t0 = 0, style = 'whip') {
      if (style === 'whip') return Cam.whipIn(tl, sel, t0);
      const S = {
        slide: [{ x: 280, scale: 1.32, filter: 'blur(14px)' }, { x: 0, scale: 1, filter: 'blur(0px)' }, 8, 'power3.out'],
        rise: [{ y: 165, scale: 1.34, filter: 'blur(14px)' }, { y: 0, scale: 1, filter: 'blur(0px)' }, 8, 'power3.out'],
        zoom_through: [{ scale: 1.5, filter: 'blur(10px)' }, { scale: 1, filter: 'blur(0px)' }, 9, 'power3.out'],
        pull_back: [{ scale: 2.1, filter: 'blur(6px)' }, { scale: 1, filter: 'blur(0px)' }, 16, 'power3.out'],
        dip: [{ filter: 'brightness(0.12)' }, { filter: 'brightness(1)' }, 10, 'sine.out'],
        iris: [{ clipPath: 'circle(3% at 50% 50%)' }, { clipPath: 'circle(76% at 50% 50%)' }, 10, 'power2.out'],
        wipe: [{ clipPath: 'inset(0% 92% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 0%)' }, 8, 'power2.out'],
      }[style];
      if (S) tl.fromTo(sel, S[0], Object.assign({}, S[1], { duration: S[2] * F, ease: S[3], immediateRender: true }), t0);
    },
    shake(tl, sel, t, amp = 8, frames = 4) {
      for (let i = 0; i < frames; i++) { const k = (i % 2 ? -1 : 1) * amp * (1 - i / frames); tl.set(sel, { x: k, y: -k * 0.6 }, t + i * F); }
      tl.set(sel, { x: 0, y: 0 }, t + frames * F);
    },
    pushThrough(tl, sel, t0, dur, px = 960, py = 540) {
      tl.fromTo(sel, { scale: 1, x: 0, y: 0 }, { scale: 4, x: (960 - px) * 4, y: (540 - py) * 4, duration: dur, ease: 'power3.in', immediateRender: false }, t0);
    },
  };
  const fmt = (v, o) => {
    let s = v.toFixed(o.decimals || 0);
    if (o.commas !== false) { const [a, b] = s.split('.'); s = a.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + (b ? '.' + b : ''); }
    return (o.prefix || '') + s + (o.suffix || '');
  };
  const Fx = {
    count(tl, sel, t0, dur, from, to, o = {}) {
      const el = typeof sel === 'string' ? document.querySelector(sel) : sel, obj = { v: from };
      el.textContent = fmt(from, o);
      tl.fromTo(obj, { v: from }, { v: to, duration: dur, ease: 'power2.out', immediateRender: false, onUpdate: () => { el.textContent = fmt(obj.v, o); } }, t0);
    },
    pulse(tl, sel, t0, t1, period = 0.8, s = 1.06) {
      let t = t0, up = true; while (t < t1) { const d = Math.min(period, t1 - t);
        tl.fromTo(sel, { scale: up ? 1 : s }, { scale: up ? s : 1, duration: d, ease: 'sine.inOut', immediateRender: false }, t); t += period; up = !up; }
    },
    // continuous set motion: .amb drift (data-vx/vy px/s), .smoke puffs rise and fade, .led blink. Called for every shot.
    // HyperFrames re-instantiates a composition's DOM after its script runs, so tweens must target id SELECTORS,
    // never element objects: every animated element gets an id here first.
    ambient(tl, root, dur) {
      const base = root.replace(/^#/, '');
      document.querySelectorAll(root + ' .amb').forEach((el, i) => {
        el.id = el.id || `${base}-amb${i}`;
        const vx = (+el.dataset.vx || 0) * 1.5, vy = (+el.dataset.vy || 0) * 1.5;
        tl.fromTo('#' + el.id, { x: 0, y: 0 }, { x: vx * dur, y: vy * dur, duration: dur, ease: 'none', immediateRender: true }, 0);
      });
      document.querySelectorAll(root + ' .rays').forEach((el, i) => {
        el.id = el.id || `${base}-rays${i}`;
        tl.fromTo('#' + el.id, { rotation: 0, svgOrigin: `${el.dataset.cx} ${el.dataset.cy}` }, { rotation: 5 * dur, svgOrigin: `${el.dataset.cx} ${el.dataset.cy}`, duration: dur, ease: 'none', immediateRender: true }, 0);
      });
      document.querySelectorAll(root + ' .smoke').forEach((el, i) => {
        el.id = el.id || `${base}-smoke${i}`;
        const k = +el.dataset.k || 0, P = 2.4;
        for (let t = -k * P / 4; t < dur; t += P) {
          tl.fromTo('#' + el.id, { x: 0, y: 0, scale: 0.5, opacity: 0.95, transformOrigin: '50% 50%' },
            { x: 70, y: -230, scale: 1.9, opacity: 0, duration: P, ease: 'none', immediateRender: t <= 0 }, Math.max(0, t));
        }
      });
      Fx.blinkLeds(tl, root, 0, dur);
    },
    blinkLeds(tl, root, t0, t1) {
      const base = root.replace(/^#/, '');
      document.querySelectorAll(root + ' .led').forEach((l, i) => {
        l.id = l.id || `${base}-led${i}`;
        let t = t0 + (i % 7) * 0.13, on = false;
        while (t < t1) { tl.set('#' + l.id, { attr: { opacity: on ? 1 : 0.25 } }, t); on = !on; t += 0.4 + ((i * 7) % 5) * 0.11; }
      });
    },
  };
  IL.Cam = Cam; IL.Fx = Fx;
})();
