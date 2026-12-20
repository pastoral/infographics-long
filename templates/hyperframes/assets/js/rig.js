/* infographic-long — lineless flat-vector SVG character rig (window.IL.Rig)
 *
 * 0 px outlines, 2-tone cel shading, articulated arms, expression + viseme swaps, blinks, idle breathing.
 * Stateless for HyperFrames: every change is a tl.set / tl.fromTo on pre-built layers (opacity / transform attr), so any
 * render worker can seek to any time.
 *
 *   IL.Rig.mount(parentEl, id, opts)  -> builds the character inside parentEl (absolute, px in the 1920x1080 set)
 *     opts: preset ('trader_f' …, see PRESETS), x, y (feet centre, px), h (height px, default 760), flip (face left),
 *           any preset key override (skin, hair, hairStyle, top, topShadow, pants, tie, glasses, beard, eyes, build)
 *   IL.Rig.pose(tl, id, pose, t, dur=0.28)   poses: idle point point_up think shrug arms_up facepalm phone crossed
 *                                             hips present hold typing wave fist
 *   IL.Rig.expr(tl, id, expr, t)             exprs: neutral happy worried shocked angry sad smug determined
 *   IL.Rig.talk(tl, id, words, t0, t1)       words = [{s,e}] in scene-local seconds; mouth visemes while speaking
 *   IL.Rig.blink(tl, id, t0, t1, seed)       blinks every 2-5 s (4 frames)
 *   IL.Rig.idle(tl, id, t0, t1)              breathing + sway, always on
 *   IL.Rig.look(tl, id, dx, dy, t)           pupils shift (-1..1)
 *   IL.Rig.head(id) -> {x, y, r}             head centre in set px (for ECU punch-ins)
 * Call pose/expr for one character in time order (the rig remembers the previous pose to tween from).
 */
(function () {
  const IL = (window.IL = window.IL || {});
  const FPS = 30;

  const PRESETS = {
    trader_f:    { skin: '#c98b67', hair: '#2a1a1e', hairStyle: 'long',   top: '#4a3a8c', topShadow: '#3a2c70', shirt: '#eef1f5', pants: '#2c2a52', shoes: '#1d1b2e', eyes: 'dot', outfit: 'suit' },
    executive:   { skin: '#e2a97e', hair: '#3b2f2f', hairStyle: 'short',  top: '#313a50', topShadow: '#232a3b', shirt: '#eef1f5', pants: '#21243c', shoes: '#16142f', tie: '#e52521', eyes: 'dot', outfit: 'suit' },
    official:    { skin: '#f0c4a0', hair: '#8a7a70', hairStyle: 'bald',   top: '#2d2f38', topShadow: '#1f2128', shirt: '#ffffff', pants: '#1f2128', shoes: '#121318', tie: '#f5a623', eyes: 'ring', glasses: true, outfit: 'suit' },
    director_m:  { skin: '#a8714e', hair: '#1c1a1f', hairStyle: 'short',  top: '#5b4a42', topShadow: '#463831', shirt: '#e9e4de', pants: '#3a2f2a', shoes: '#1b1614', tie: '#8c2f2a', eyes: 'dot', outfit: 'suit' },
    teacher_old: { skin: '#e8b996', hair: '#b9bcc4', hairStyle: 'bun',    top: '#5e7f8f', topShadow: '#4a6673', shirt: '#dfe6ea', pants: '#3d4a57', shoes: '#262d36', eyes: 'dot', outfit: 'cardigan' },
    worker:      { skin: '#8d5a3b', hair: '#17130f', hairStyle: 'curly',  top: '#cb724f', topShadow: '#ad5a3a', shirt: '#cb724f', pants: '#37475a', shoes: '#22262e', eyes: 'dot', outfit: 'tshirt' },
    techie:      { skin: '#f0c4a0', hair: '#1a2238', hairStyle: 'swept',  top: '#ffffff', topShadow: '#d9dee6', shirt: '#ffffff', pants: '#2d3748', shoes: '#1e2533', eyes: 'dot', outfit: 'tshirt', sleeves: '#6b7280' },
    scientist:   { skin: '#c6865c', hair: '#1e2436', hairStyle: 'short',  top: '#f4f6f8', topShadow: '#d5dde6', shirt: '#8fb3cf', pants: '#313a50', shoes: '#212838', eyes: 'dot', outfit: 'labcoat' },
    agent:       { skin: '#6e4630', hair: '#111', hairStyle: 'short',     top: '#1f2a44', topShadow: '#141c30', shirt: '#1f2a44', pants: '#1a2236', shoes: '#0e121c', eyes: 'dot', outfit: 'uniform', badge: '#f5a623' },
    citizen_f:   { skin: '#e2a97e', hair: '#6b3e26', hairStyle: 'bob',    top: '#29a5dc', topShadow: '#1d86b8', shirt: '#29a5dc', pants: '#37475a', shoes: '#263342', eyes: 'dot', outfit: 'tshirt' },
    founder:     { skin: '#e9b48f', hair: '#13263d', hairStyle: 'ponytail', top: '#ffffff', topShadow: '#dde2ea', shirt: '#ffffff', pants: '#273246', shoes: '#141b26', eyes: 'dot', outfit: 'tshirt', sleeves: '#7c8796' },
    elder_m:     { skin: '#e6b28f', hair: '#d8dade', hairStyle: 'bald',   top: '#1f2533', topShadow: '#151a25', shirt: '#ffffff', pants: '#1b202b', shoes: '#0f1218', tie: '#c62828', eyes: 'ring', glasses: true, beard: '#e8eaee', outfit: 'suit' },
  };

  const POSES = { // [shoulderL, elbowL, shoulderR, elbowR] degrees; + swings the hand toward screen-left
    idle: [8, 4, -8, -4], point: [8, 4, -96, -8], point_up: [8, 4, -158, -6], think: [8, 4, 28, 148],
    shrug: [30, 128, -30, -128], arms_up: [158, 14, -158, -14], facepalm: [8, 4, 34, 160], phone: [8, 4, -119, 245],
    crossed: [-34, -98, 34, 98], hips: [31, -62, -31, 62], present: [48, -24, -48, 24], hold: [-14, -78, 14, 78],
    typing: [-8, -66, 8, 66], wave: [8, 4, -140, -40], fist: [8, 4, -40, -150],
  };

  const SHOULDER = { L: [126, 316], R: [274, 316] };
  const UPPER = 150, FORE = 140;
  const state = {};
  const shade = (hex, k) => { // k<1 darker, k>1 lighter
    const n = parseInt(hex.replace('#', '').padEnd(6, '0').slice(0, 6), 16);
    let r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
    const f = (c) => Math.max(0, Math.min(255, Math.round(k < 1 ? c * k : c + (255 - c) * (k - 1))));
    return '#' + ((1 << 24) | (f(r) << 16) | (f(g) << 8) | f(b)).toString(16).slice(1);
  };

  function hairBack(c) {
    const h = c.hair;
    if (c.hairStyle === 'long') return `<path d="M88 330 Q60 70 200 40 Q340 70 312 330 Q300 350 270 340 L130 340 Q100 350 88 330 Z" fill="${shade(h, 0.85)}"/>`;
    if (c.hairStyle === 'ponytail') return `<path d="M262 90 Q330 110 318 230 Q312 280 290 300 Q300 220 268 160 Z" fill="${shade(h, 0.85)}"/>`;
    return '';
  }
  function hairFront(c) {
    const h = c.hair, hs = shade(h, 0.82);
    switch (c.hairStyle) {
      case 'bald': return `<ellipse cx="118" cy="140" rx="15" ry="32" fill="${h}"/><ellipse cx="282" cy="140" rx="15" ry="32" fill="${hs}"/>`;
      case 'short': return `<path d="M112 146 Q104 46 200 42 Q296 46 288 146 Q276 98 200 92 Q124 98 112 146 Z" fill="${h}"/><path d="M200 42 Q296 46 288 146 Q276 98 200 92 Z" fill="${hs}"/>`;
      case 'swept': return `<path d="M110 156 Q98 44 206 40 Q300 46 290 132 Q252 74 168 96 Q136 108 110 156 Z" fill="${h}"/><path d="M206 40 Q300 46 290 132 Q252 74 200 86 Z" fill="${hs}"/>`;
      case 'bob': return `<path d="M98 236 Q84 46 200 40 Q316 46 302 236 L280 236 Q288 112 200 98 Q112 112 120 236 Z" fill="${h}"/><path d="M200 40 Q316 46 302 236 L280 236 Q288 112 200 98 Z" fill="${hs}"/>`;
      case 'long': return `<path d="M104 210 Q92 46 204 40 Q312 48 298 200 Q270 96 196 98 Q136 104 104 210 Z" fill="${h}"/>`;
      case 'bun': return `<circle cx="200" cy="40" r="34" fill="${hs}"/><path d="M112 150 Q104 50 200 46 Q296 50 288 150 Q276 100 200 94 Q124 100 112 150 Z" fill="${h}"/>`;
      case 'ponytail': return `<path d="M110 150 Q100 46 200 42 Q300 46 290 150 Q276 96 200 92 Q124 96 110 150 Z" fill="${h}"/>`;
      case 'curly': { let s = ''; const pts = [[118, 120], [134, 82], [166, 58], [200, 50], [234, 58], [266, 82], [282, 120], [150, 72], [250, 72]];
        pts.forEach(([x, y], i) => { s += `<circle cx="${x}" cy="${y}" r="${30 - (i > 6 ? 4 : 0)}" fill="${i % 2 ? hs : h}"/>`; }); return s; }
      default: return '';
    }
  }

  function face(c, id) {
    const sk = c.skin, sd = shade(sk, 0.84), dark = '#2b1a1c';
    const eyeOpen = c.eyes === 'ring'
      ? `<circle cx="165" cy="146" r="17" fill="#fff"/><circle cx="235" cy="146" r="17" fill="#fff"/><g class="pup"><circle cx="165" cy="147" r="7" fill="${dark}"/><circle cx="235" cy="147" r="7" fill="${dark}"/></g>`
      : `<g class="pup"><ellipse cx="166" cy="146" rx="8" ry="11" fill="${dark}"/><ellipse cx="234" cy="146" rx="8" ry="11" fill="${dark}"/></g>`;
    const eyeClosed = `<rect x="150" y="144" width="32" height="5" rx="2.5" fill="${shade(sk, 0.6)}"/><rect x="218" y="144" width="32" height="5" rx="2.5" fill="${shade(sk, 0.6)}"/>`;
    const brow = (l, r) => `<path d="${l}" fill="${c.browColor || shade(c.hair === '#d8dade' || c.hair === '#b9bcc4' ? '#8a8d94' : c.hair, 1)}"/><path d="${r}" fill="${c.browColor || shade(c.hair === '#d8dade' || c.hair === '#b9bcc4' ? '#8a8d94' : c.hair, 1)}"/>`;
    const BROWS = {
      neutral: brow('M146 116 Q166 106 186 114 L185 121 Q166 114 147 122 Z', 'M214 114 Q234 106 254 116 L253 122 Q234 114 215 121 Z'),
      happy: brow('M146 112 Q166 100 186 110 L185 117 Q166 108 147 118 Z', 'M214 110 Q234 100 254 112 L253 118 Q234 108 215 117 Z'),
      worried: brow('M146 120 Q168 112 186 102 L188 109 Q170 120 148 127 Z', 'M214 102 Q232 112 254 120 L252 127 Q230 120 212 109 Z'),
      shocked: brow('M146 104 Q166 90 186 100 L185 107 Q166 98 147 110 Z', 'M214 100 Q234 90 254 104 L253 110 Q234 98 215 107 Z'),
      angry: brow('M146 108 Q168 114 188 124 L186 131 Q166 122 147 116 Z', 'M212 124 Q232 114 254 108 L253 116 Q234 122 214 131 Z'),
      sad: brow('M148 124 Q168 116 186 106 L187 113 Q170 122 149 131 Z', 'M213 106 Q231 116 252 124 L251 131 Q230 122 213 113 Z'),
      smug: brow('M146 118 Q166 112 186 118 L185 124 Q166 118 147 124 Z', 'M214 108 Q234 98 254 108 L253 115 Q234 106 215 115 Z'),
      determined: brow('M146 112 Q168 112 188 120 L187 127 Q166 120 147 119 Z', 'M212 120 Q232 112 254 112 L253 119 Q234 120 213 127 Z'),
    };
    const m = '#5a1f24', tongue = '#d4626a', teeth = '#ffffff';
    const MOUTHS = {
      neutral: `<rect x="184" y="200" width="32" height="7" rx="3.5" fill="${m}"/>`,
      happy: `<path d="M172 196 Q200 228 228 196 Z" fill="${m}"/><path d="M178 197 L222 197 L219 204 L181 204 Z" fill="${teeth}"/>`,
      worried: `<path d="M178 208 Q189 198 200 206 Q211 214 222 204 L222 210 Q211 220 200 212 Q189 204 178 214 Z" fill="${m}"/>`,
      shocked: `<ellipse cx="200" cy="210" rx="17" ry="22" fill="${m}"/><ellipse cx="200" cy="222" rx="10" ry="7" fill="${tongue}"/>`,
      angry: `<rect x="176" y="198" width="48" height="18" rx="5" fill="${m}"/><rect x="179" y="200" width="42" height="7" rx="2" fill="${teeth}"/>`,
      sad: `<path d="M176 214 Q200 192 224 214 L220 217 Q200 202 180 217 Z" fill="${m}"/>`,
      smug: `<path d="M180 206 Q206 212 224 196 L226 201 Q208 220 180 211 Z" fill="${m}"/>`,
      determined: `<rect x="180" y="202" width="40" height="8" rx="4" fill="${m}"/>`,
      v_a: `<ellipse cx="200" cy="208" rx="16" ry="13" fill="${m}"/><ellipse cx="200" cy="215" rx="9" ry="5" fill="${tongue}"/>`,
      v_o: `<ellipse cx="200" cy="208" rx="10" ry="12" fill="${m}"/>`,
      v_e: `<rect x="180" y="201" width="40" height="12" rx="6" fill="${m}"/><rect x="183" y="202" width="34" height="4" rx="2" fill="${teeth}"/>`,
    };
    let s = `<defs><clipPath id="${id}-fc"><ellipse cx="200" cy="150" rx="86" ry="98"/></clipPath></defs>`;
    s += `<ellipse cx="114" cy="156" rx="15" ry="22" fill="${sk}"/><ellipse cx="286" cy="156" rx="15" ry="22" fill="${sd}"/>`;
    s += `<ellipse cx="200" cy="150" rx="86" ry="98" fill="${sd}"/><g clip-path="url(#${id}-fc)"><ellipse cx="184" cy="146" rx="86" ry="104" fill="${sk}"/></g>`;
    s += `<path d="M200 156 Q210 178 202 186 L194 186 Q198 176 200 156 Z" fill="${sd}"/>`; // nose
    if (c.beard) s += `<path d="M116 168 Q118 266 200 268 Q282 266 284 168 Q262 236 200 238 Q138 236 116 168 Z" fill="${c.beard}"/><path d="M170 190 Q200 178 230 190 Q214 196 200 194 Q186 196 170 190 Z" fill="${c.beard}"/>`;
    s += `<g class="eyes-open">${eyeOpen}</g><g class="eyes-closed" opacity="0">${eyeClosed}</g>`;
    if (c.glasses) s += `<path fill-rule="evenodd" fill="#1d1f27" d="M138 126 h56 a8 8 0 0 1 8 8 v24 a8 8 0 0 1 -8 8 h-56 a8 8 0 0 1 -8 -8 v-24 a8 8 0 0 1 8 -8 Z M142 132 h48 a4 4 0 0 1 4 4 v20 a4 4 0 0 1 -4 4 h-48 a4 4 0 0 1 -4 -4 v-20 a4 4 0 0 1 4 -4 Z"/><path fill-rule="evenodd" fill="#1d1f27" d="M206 126 h56 a8 8 0 0 1 8 8 v24 a8 8 0 0 1 -8 8 h-56 a8 8 0 0 1 -8 -8 v-24 a8 8 0 0 1 8 -8 Z M210 132 h48 a4 4 0 0 1 4 4 v20 a4 4 0 0 1 -4 4 h-48 a4 4 0 0 1 -4 -4 v-20 a4 4 0 0 1 4 -4 Z"/><rect x="194" y="138" width="12" height="5" fill="#1d1f27"/>`;
    for (const [k, v] of Object.entries(BROWS)) s += `<g class="brow brow-${k}" opacity="${k === 'neutral' ? 1 : 0}">${v}</g>`;
    for (const [k, v] of Object.entries(MOUTHS)) s += `<g class="mouth mouth-${k}" opacity="${k === 'neutral' ? 1 : 0}">${v}</g>`;
    return s;
  }

  function arm(c, side, sleeve, sleeveSd) {
    const [x, y] = SHOULDER[side], hand = c.skin;
    const w = 46;
    const up = `<rect x="${x - w / 2}" y="${y - 18}" width="${w}" height="${UPPER + 22}" rx="${w / 2}" fill="${side === 'R' ? sleeveSd : sleeve}"/>`;
    const fore = `<rect x="${x - w / 2 + 3}" y="${y + UPPER - 22}" width="${w - 6}" height="${FORE + 16}" rx="${(w - 6) / 2}" fill="${c.outfit === 'tshirt' ? (side === 'R' ? shade(hand, 0.86) : hand) : (side === 'R' ? sleeveSd : sleeve)}"/>`;
    const palm = `<circle cx="${x}" cy="${y + UPPER + FORE}" r="25" fill="${side === 'R' ? shade(hand, 0.9) : hand}"/>`;
    return `<g class="arm arm${side}" transform="rotate(0 ${x} ${y})">${up}<g class="fore fore${side}" transform="rotate(0 ${x} ${y + UPPER})">${fore}${palm}</g></g>`;
  }

  function body(c, id) {
    const b = c.build || 1, X = (v) => 200 + (v - 200) * b;
    const top = c.top, ts = c.topShadow || shade(top, 0.8), pants = c.pants, ps = shade(pants, 0.8);
    const sleeve = c.sleeves || top, sleeveSd = shade(sleeve, 0.82);
    let s = hairBack(c);
    // legs + shoes
    s += `<rect x="${X(148)}" y="590" width="53" height="285" rx="14" fill="${pants}"/><rect x="${X(199)}" y="590" width="53" height="285" rx="14" fill="${ps}"/>`;
    s += `<path d="M${X(134)} 898 Q${X(134)} 862 ${X(170)} 862 L${X(199)} 862 L${X(199)} 898 Z" fill="${c.shoes}"/><path d="M${X(201)} 862 L${X(230)} 862 Q${X(266)} 862 ${X(266)} 898 L${X(201)} 898 Z" fill="${shade(c.shoes, 0.8)}"/>`;
    // arm behind body (left)
    s += arm(c, 'L', sleeve, sleeveSd);
    // torso
    const tor = `M${X(112)} 336 Q${X(112)} 294 ${X(152)} 290 L${X(248)} 290 Q${X(288)} 294 ${X(288)} 336 L${X(274)} 612 L${X(126)} 612 Z`;
    s += `<path d="${tor}" fill="${top}"/><path d="M200 290 L${X(248)} 290 Q${X(288)} 294 ${X(288)} 336 L${X(274)} 612 L200 612 Z" fill="${ts}"/>`;
    s += `<rect x="182" y="236" width="36" height="66" fill="${shade(c.skin, 0.84)}"/>`;
    if (c.outfit === 'suit' || c.outfit === 'uniform') {
      s += `<path d="M174 290 L226 290 L200 372 Z" fill="${c.shirt}"/>`;
      if (c.tie) s += `<path d="M193 300 L207 300 L211 388 L200 404 L189 388 Z" fill="${c.tie}"/>`;
      s += `<path d="M170 288 L200 378 L184 400 L156 300 Z" fill="${shade(top, 1.12)}"/><path d="M230 288 L200 378 L216 400 L244 300 Z" fill="${shade(ts, 1.08)}"/>`;
      if (c.badge) s += `<rect x="${X(232)}" y="356" width="24" height="30" rx="4" fill="${c.badge}"/>`;
    } else if (c.outfit === 'labcoat') {
      s += `<path d="M178 290 L222 290 L200 344 Z" fill="${c.shirt}"/><rect x="196" y="344" width="8" height="268" fill="${shade(top, 0.86)}"/>`;
    } else if (c.outfit === 'cardigan') {
      s += `<path d="M176 290 L224 290 L200 340 Z" fill="${c.shirt}"/><rect x="194" y="340" width="12" height="272" fill="${shade(top, 0.8)}"/><circle cx="200" cy="420" r="5" fill="#e8e0d0"/><circle cx="200" cy="480" r="5" fill="#e8e0d0"/>`;
    } else {
      s += `<path d="M180 288 Q200 316 220 288 Z" fill="${shade(c.skin, 0.84)}"/>`;
    }
    s += arm(c, 'R', sleeve, sleeveSd);
    s += `<g class="headg">${face(c, id)}${hairFront(c)}</g>`;
    return s;
  }

  function mount(parent, id, opts = {}) {
    const p = typeof parent === 'string' ? document.querySelector(parent) : parent;
    document.querySelectorAll('#' + id).forEach((e) => e.remove()); // idempotent: HyperFrames may run a scene script twice
    const c = Object.assign({}, PRESETS[opts.preset || 'executive'] || PRESETS.executive, opts);
    const h = c.h || 760, w = h * 0.4; // h = full svg box; feet at 0.898 h
    const x = c.x ?? 960, y = c.y ?? 960;
    const el = document.createElement('div');
    el.id = id; el.className = 'il-char';
    el.style.cssText = `position:absolute;left:${x - w / 2}px;top:${y - h * 0.898}px;width:${w}px;height:${h}px;`;
    el.innerHTML = `<div class="il-flip" style="width:100%;height:100%;${c.flip ? 'transform:scaleX(-1);' : ''}"><svg class="il-body" viewBox="0 0 400 1000" width="100%" height="100%" style="overflow:visible">${body(c, id)}</svg></div>`;
    p.appendChild(el);
    state[id] = { pose: POSES.idle.slice(), expr: 'neutral', x, y, h, w, flip: !!c.flip };
    // initial idle pose
    setPoseNow(el, POSES[c.pose || 'idle']);
    state[id].pose = POSES[c.pose || 'idle'].slice();
    if (c.expr && c.expr !== 'neutral') { swap(el, 'brow', c.expr); swap(el, 'mouth', c.expr); state[id].expr = c.expr; }
    return el;
  }
  const $ = (id) => document.getElementById(id);
  function swap(el, kind, name) { el.querySelectorAll('.' + kind).forEach((g) => g.setAttribute('opacity', g.classList.contains(`${kind}-${name}`) ? 1 : 0)); }
  function armT(side, a, e) {
    const [x, y] = SHOULDER[side];
    return [`rotate(${a} ${x} ${y})`, `rotate(${e} ${x} ${y + UPPER})`];
  }
  function setPoseNow(el, P) {
    const [aL, fL] = armT('L', P[0], P[1]), [aR, fR] = armT('R', P[2], P[3]);
    el.querySelector('.armL').setAttribute('transform', aL); el.querySelector('.foreL').setAttribute('transform', fL);
    el.querySelector('.armR').setAttribute('transform', aR); el.querySelector('.foreR').setAttribute('transform', fR);
  }
  function pose(tl, id, name, t, dur = 0.28) {
    const el = $(id), P = POSES[name] || POSES.idle, Q = state[id].pose;
    const sel = (c) => el.querySelector(c);
    const pairs = [['.armL', armT('L', Q[0], Q[1])[0], armT('L', P[0], P[1])[0]], ['.foreL', armT('L', Q[0], Q[1])[1], armT('L', P[0], P[1])[1]],
      ['.armR', armT('R', Q[2], Q[3])[0], armT('R', P[2], P[3])[0]], ['.foreR', armT('R', Q[2], Q[3])[1], armT('R', P[2], P[3])[1]]];
    for (const [c, a, b] of pairs) tl.fromTo(sel(c), { attr: { transform: a } }, { attr: { transform: b }, duration: dur, ease: 'back.out(1.6)', immediateRender: false }, t);
    state[id].pose = P.slice();
  }
  function setGroup(tl, el, kind, name, t) {
    el.querySelectorAll('.' + kind).forEach((g) => tl.set(g, { attr: { opacity: g.classList.contains(`${kind}-${name}`) ? 1 : 0 } }, t));
  }
  function expr(tl, id, name, t) {
    const el = $(id); setGroup(tl, el, 'brow', name, t); setGroup(tl, el, 'mouth', name, t); state[id].expr = name;
  }
  function talk(tl, id, words, t0 = 0, t1 = 1e9) {
    const el = $(id), rest = state[id].expr || 'neutral';
    const shapes = ['v_a', 'v_e', 'v_o', 'v_a'];
    let k = 0;
    for (const w of words) {
      if (w.s < t0 || w.s >= t1) continue;
      const d = Math.max(0.1, w.e - w.s), n = Math.max(1, Math.round(d / 0.16));
      for (let i = 0; i < n; i++) setGroup(tl, el, 'mouth', shapes[(k++) % shapes.length], w.s + (i * d) / n);
      setGroup(tl, el, 'mouth', rest, w.e);
    }
  }
  function blink(tl, id, t0, t1, seed = 1) {
    const el = $(id), o = el.querySelector('.eyes-open'), c = el.querySelector('.eyes-closed');
    let r = seed * 9301 + 49297, t = t0 + 0.6;
    const rnd = () => ((r = (r * 9301 + 49297) % 233280) / 233280);
    while (t < t1 - 0.2) {
      tl.set(o, { attr: { opacity: 0 } }, t); tl.set(c, { attr: { opacity: 1 } }, t);
      tl.set(o, { attr: { opacity: 1 } }, t + 4 / FPS); tl.set(c, { attr: { opacity: 0 } }, t + 4 / FPS);
      t += 2 + rnd() * 3;
    }
  }
  function idle(tl, id, t0, t1) {
    const el = $(id), body = el.querySelector('.il-body'), head = el.querySelector('.headg');
    const per = 1.6; let t = t0, up = true;
    while (t < t1) {
      const d = Math.min(per, t1 - t);
      tl.fromTo(body, { scaleY: up ? 1 : 1.018, transformOrigin: '50% 100%' }, { scaleY: up ? 1.018 : 1, duration: d, ease: 'sine.inOut', immediateRender: false }, t);
      tl.fromTo(head, { rotation: up ? -2.2 : 2.2, svgOrigin: '200 250' }, { rotation: up ? 2.2 : -2.2, svgOrigin: '200 250', duration: d, ease: 'sine.inOut', immediateRender: false }, t);
      t += per; up = !up;
    }
  }
  function look(tl, id, dx = 0, dy = 0, t = 0) {
    $(id).querySelectorAll('.pup').forEach((p) => tl.set(p, { x: dx * 6, y: dy * 5 }, t));
  }
  function head(id) {
    const s = state[id], k = s.h / 1000, w = s.w;
    const hx = s.flip ? 400 - 200 : 200;
    return { x: s.x - w / 2 + hx * (w / 400), y: s.y - s.h * 0.898 + 150 * k, r: 100 * k };
  }
  IL.Rig = { PRESETS, POSES, mount, pose, expr, talk, blink, idle, look, head, shade };
})();
