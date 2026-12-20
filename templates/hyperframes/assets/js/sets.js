/* infographic-long — lineless flat-vector sets (window.IL.Sets), 1920x1080, 2-tone, no strokes.
 *   IL.Sets.mount(parentEl, name, opts)  -> appends <svg class="il-set"> (full frame, slightly oversized for camera moves)
 *   names: office, trading_floor, living_room, bank_exterior, government, city_skyline, data_center, podium_hall,
 *          boardroom, street, factory_iso, textured, gradient, vault
 *   opts: palette overrides {wall, wall2, floor, floor2, sky, accent, dark, dark2}, seed, color (textured), rays/rayX/rayY/glow (textured sun rays, gold|silver), night
 * Sets are drawn 2112x1188 (10 % bleed) centred, so 1.1x of headroom exists for creeps and whips without edges showing.
 */
(function () {
  const IL = (window.IL = window.IL || {});
  const W = 1920, H = 1080, BX = 96, BY = 54; // bleed
  const D = { wall: '#f0eeed', wall2: '#daddda', floor: '#ebd2b0', floor2: '#d9bb94', sky: '#a3c6d6', accent: '#4689b3',
    accent2: '#29a5dc', dark: '#313a50', dark2: '#21243c', red: '#e52521', gold: '#f5a623', wood: '#cb724f', plant: '#3f8f5a' };
  const shade = (h, k) => IL.Rig ? IL.Rig.shade(h, k) : h;
  const R = (x, y, w, h, f, rx = 0, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${f}" ${extra}/>`;
  let GID = 0;
  const rng = (seed) => { let r = seed * 7919 + 13; return () => ((r = (r * 9301 + 49297) % 233280) / 233280); };

  function windowCity(x, y, w, h, P, night) {
    let s = R(x, y, w, h, night ? '#1c2440' : P.sky, 10);
    const r = rng(x + y);
    for (let i = 0; i < 7; i++) {
      const bw = w / 7 * (0.7 + r() * 0.5), bh = h * (0.3 + r() * 0.6), bx = x + i * w / 7;
      s += R(bx, y + h - bh, bw, bh, night ? '#2c3658' : shade(P.sky, 0.78), 0);
      for (let k = 0; k < 4; k++) s += R(bx + 8, y + h - bh + 14 + k * 26, bw - 16, 8, night ? '#f5d26b' : shade(P.sky, 0.9), 0, `opacity="${night ? 0.7 : 0.6}"`);
    }
    s += R(x, y, w, 16, shade(P.wall2, 0.9)) + R(x, y + h - 14, w, 14, shade(P.wall2, 0.85)) + R(x + w / 2 - 6, y, 12, h, shade(P.wall2, 0.9));
    return s;
  }
  function plant(x, y, s = 1, P = D) {
    return `<g transform="translate(${x} ${y}) scale(${s})"><path d="M-40 0 L40 0 L30 70 L-30 70 Z" fill="${P.wood}"/><path d="M0 0 L40 0 L30 70 L0 70 Z" fill="${shade(P.wood, 0.85)}"/>`
      + `<ellipse cx="-22" cy="-40" rx="26" ry="48" fill="${P.plant}"/><ellipse cx="22" cy="-50" rx="26" ry="56" fill="${shade(P.plant, 0.85)}"/><ellipse cx="0" cy="-70" rx="22" ry="50" fill="${shade(P.plant, 1.15)}"/></g>`;
  }
  function monitor(x, y, w, h, P, screen = '#1e2a44') {
    return R(x, y, w, h, P.dark2, 14) + R(x + 12, y + 12, w - 24, h - 24, screen, 6)
      + R(x + w / 2 - 14, y + h, 28, 50, P.dark) + R(x + w / 2 - 70, y + h + 46, 140, 14, P.dark, 7);
  }
  function screenBars(x, y, w, h, colors) {
    let s = ''; const n = 6;
    for (let i = 0; i < n; i++) { const bh = h * (0.25 + ((i * 37) % 60) / 100); s += R(x + i * w / n + 6, y + h - bh, w / n - 12, bh, colors[i % colors.length], 3); }
    return s;
  }

  const SETS = {
    office(P) {
      let s = R(0, 0, 2112, 1188, P.wall) + R(0, 0, 2112, 120, P.wall2);
      s += windowCity(1180, 200, 620, 420, P, P.night);
      s += R(260, 230, 340, 220, '#ffffff', 8) + R(280, 250, 300, 16, P.accent2) + R(280, 280, 220, 12, P.wall2) + R(280, 300, 260, 12, P.wall2) + screenBars(300, 330, 260, 100, [P.accent, P.red, P.gold]);
      s += R(0, 860, 2112, 328, P.floor) + R(0, 860, 2112, 22, P.floor2);
      s += R(160, 700, 1100, 40, P.wood, 6) + R(160, 740, 1100, 18, shade(P.wood, 0.8)) + R(200, 758, 30, 190, shade(P.wood, 0.75)) + R(1190, 758, 30, 190, shade(P.wood, 0.75));
      s += monitor(520, 470, 300, 200, P, '#e9f2f8') + screenBars(560, 510, 220, 120, [P.accent2, P.accent, P.red]);
      s += plant(1900, 850, 1.3, P) + plant(110, 860, 1, P);
      return s;
    },
    trading_floor(P) {
      let s = R(0, 0, 2112, 1188, P.night ? '#1d2236' : '#2b3350');
      for (let i = 0; i < 5; i++) {
        const x = 120 + i * 390;
        s += R(x, 140, 350, 210, '#0f1424', 12) + R(x + 14, 154, 322, 182, '#132044', 6);
        let pts = ''; for (let k = 0; k <= 10; k++) pts += `${x + 24 + k * 30},${300 - ((k * 53 + i * 31) % 120)} `;
        s += `<polyline points="${pts}" fill="none" stroke="${i % 2 ? P.red : '#3ddc84'}" stroke-width="5" stroke-linejoin="round"/>`;
        s += R(x + 24, 170, 120, 14, i % 2 ? P.red : '#3ddc84', 4);
      }
      s += R(0, 380, 2112, 30, '#3a4466') + R(0, 840, 2112, 348, '#39415e') + R(0, 840, 2112, 18, '#2c3350');
      for (let i = 0; i < 4; i++) s += R(80 + i * 500, 690, 440, 34, '#5d6787', 6) + monitor(130 + i * 500, 540, 160, 110, P, '#0f1f3d') + monitor(310 + i * 500, 540, 160, 110, P, '#0f1f3d');
      return s;
    },
    living_room(P) {
      const wall = P.wallLiving || '#5b5ec9', w2 = shade(wall, 0.86);
      let s = R(0, 0, 2112, 1188, wall) + R(0, 760, 2112, 428, shade(wall, 0.7));
      s += R(1320, 180, 420, 520, w2, 8);
      for (let r = 0; r < 4; r++) s += R(1330, 200 + r * 125, 400, 12, shade(wall, 0.72)) + R(1360 + (r * 70) % 200, 230 + r * 125, 70, 90, shade(wall, 1.2), 6);
      s += `<ellipse cx="520" cy="170" rx="60" ry="34" fill="${shade(wall, 1.15)}"/>` + R(516, 0, 8, 140, shade(wall, 0.7));
      s += R(260, 560, 700, 200, shade(wall, 0.78), 40) + R(220, 600, 80, 200, shade(wall, 0.72), 30) + R(920, 600, 80, 200, shade(wall, 0.72), 30) + R(300, 660, 620, 90, shade(wall, 0.84), 24);
      return s;
    },
    bank_exterior(P) {
      let s = R(0, 0, 2112, 1188, P.sky);
      const r = rng(3);
      for (let i = 0; i < 9; i++) { const h = 260 + r() * 260; s += R(i * 240, 760 - h, 220, h, shade(P.sky, 0.82)); }
      s += R(520, 250, 1080, 600, '#e8c766') + R(1060, 250, 540, 600, '#d9b452');
      s += `<path d="M480 260 L1060 110 L1640 260 Z" fill="#f0d27a"/><path d="M1060 110 L1640 260 L1060 260 Z" fill="#dcb75a"/>`;
      s += R(600, 300, 920, 50, '#f3db8c') + `<text x="1060" y="342" font-family="Montserrat" font-weight="900" font-size="44" fill="#6e5414" text-anchor="middle">BANK</text>`;
      for (let i = 0; i < 6; i++) s += R(610 + i * 170, 370, 60, 420, '#f7e3a4') + R(640 + i * 170, 370, 30, 420, '#e6c873');
      s += R(960, 520, 200, 330, '#6a5a4a', 100) + R(1060, 520, 100, 330, '#5a4a3c', 0);
      s += R(500, 850, 1120, 40, '#cfd3d6') + R(460, 890, 1200, 40, '#b9bec2');
      s += R(0, 930, 2112, 258, '#9aa1a6') + R(0, 930, 2112, 16, '#c7cbce');
      s += plant(420, 880, 1.2, P) + plant(1700, 880, 1.2, P);
      return s;
    },
    government(P) {
      let s = R(0, 0, 2112, 1188, P.sky) + R(0, 860, 2112, 328, '#7fbf6a') + R(0, 860, 2112, 20, '#6aa958');
      s += R(380, 380, 1360, 480, '#f4f5f7') + R(1060, 380, 680, 480, '#dfe3e8');
      s += `<path d="M360 390 L1060 250 L1760 390 Z" fill="#ffffff"/><path d="M1060 250 L1760 390 L1060 390 Z" fill="#e4e8ed"/>`;
      s += `<path d="M900 250 Q1060 60 1220 250 Z" fill="#f4f5f7"/><path d="M1060 90 Q1180 140 1220 250 L1060 250 Z" fill="#dfe3e8"/>`;
      for (let i = 0; i < 10; i++) s += R(430 + i * 128, 420, 44, 400, '#ffffff') + R(452 + i * 128, 420, 22, 400, '#e6e9ee');
      s += R(980, 640, 160, 220, '#7a6a5a', 80);
      s += R(1056, 0, 8, 100, '#8c8f96') + R(1064, 10, 120, 70, P.flag || P.accent, 2);
      return s;
    },
    city_skyline(P) {
      let s = R(0, 0, 2112, 1188, P.night ? '#18203d' : P.sky);
      const r = rng(P.seed || 5);
      for (let layer = 0; layer < 3; layer++) {
        const base = 820 + layer * 60, tone = P.night ? shade('#33406b', 0.7 + layer * 0.2) : shade(P.sky, 0.9 - layer * 0.1);
        for (let i = 0; i < 14; i++) {
          const w = 120 + r() * 120, h = 200 + r() * 420 - layer * 80, x = i * 160 - 40 + r() * 40;
          s += R(x, base - h, w, h, layer === 2 ? (P.night ? '#4b5a8c' : ['#e8d6c0', '#d7dee6', '#c9d3dd', '#e3c9b8'][i % 4]) : tone);
          if (layer === 2) for (let k = 0; k < Math.floor(h / 60); k++) s += R(x + 14, base - h + 20 + k * 60, w - 28, 16, P.night ? '#f5d26b' : '#9fc0d4', 3, `opacity="${P.night ? 0.8 : 0.7}"`);
        }
      }
      s += R(0, 990, 2112, 198, P.night ? '#121830' : '#6f7c8c');
      return s;
    },
    data_center(P) {
      let s = R(0, 0, 2112, 1188, '#cfd6e3') + R(0, 0, 2112, 360, '#e9edf4');
      s += `<path d="M0 1188 L1056 560 L2112 1188 Z" fill="#9aa6bb"/><path d="M960 1188 L1056 560 L1152 1188 Z" fill="#e0a85b" opacity="0.8"/>`;
      for (let side = -1; side <= 1; side += 2) for (let k = 0; k < 6; k++) {
        const sc = 1 - k * 0.14, w = 230 * sc, h = 520 * sc, x = 1056 + side * (180 + (5 - k) * 150 * (1 - k * 0.08)) - w / 2, y = 600 - h * 0.6;
        s += R(x, y, w, h, '#6b7385', 6) + R(x + 8, y + 8, w - 16, h - 16, '#4a5162', 4);
        for (let u = 0; u < 7; u++) { s += R(x + 14, y + 20 + u * h / 8, w - 28, h / 12, '#5c6477', 2); s += R(x + 18, y + 26 + u * h / 8, 8 * sc, 8 * sc, u % 3 ? '#3ddc84' : P.accent2, 2, `class="led"`); }
      }
      return s;
    },
    podium_hall(P) {
      const b = P.accent || '#2f4fa8';
      let s = R(0, 0, 2112, 1188, b) + `<ellipse cx="1056" cy="1240" rx="1300" ry="520" fill="${shade(b, 0.8)}"/>`;
      s += R(0, 0, 2112, 120, shade(b, 0.7));
      s += R(880, 640, 360, 420, '#dfe8f5', 10) + R(1060, 640, 180, 420, '#c3d0e3') + R(960, 700, 200, 120, P.emblem || '#2645a0', 6);
      return s;
    },
    boardroom(P) {
      let s = R(0, 0, 2112, 1188, P.wall) + windowCity(200, 140, 1700, 420, P, P.night);
      s += R(0, 760, 2112, 428, P.floor2) + `<path d="M260 760 L1850 760 L2000 960 L110 960 Z" fill="${P.wood}"/><path d="M110 960 L2000 960 L2000 990 L110 990 Z" fill="${shade(P.wood, 0.75)}"/>`;
      return s;
    },
    street(P) {
      let s = R(0, 0, 2112, 1188, P.sky);
      const r = rng(9);
      for (let i = 0; i < 8; i++) { const w = 240 + r() * 60, h = 420 + r() * 260, x = i * 270; const c = ['#e8c7a0', '#cfd8e3', '#e3b8a6', '#d7e0c9'][i % 4];
        s += R(x, 900 - h, w, h, c) + R(x + w * 0.6, 900 - h, w * 0.4, h, shade(c, 0.88));
        for (let k = 0; k < 3; k++) for (let j = 0; j < Math.floor(h / 140); j++) s += R(x + 26 + k * 72, 900 - h + 40 + j * 140, 44, 70, '#8fb6cf', 4); }
      s += R(0, 900, 2112, 60, '#bfc4c8') + R(0, 960, 2112, 228, '#7d858c');
      for (let i = 0; i < 9; i++) s += R(60 + i * 240, 1060, 120, 14, '#e8e8e8', 4);
      return s;
    },
    factory_iso(P) {
      // isometric factory: sawtooth-roof hall with glass, window band, roller door, gear sign, office block, striped
      // chimneys with smoke (.smoke, animated by IL.Fx.ambient), tanks, yard and truck. Lineless, base + shadow tones.
      const hall = P.hall || '#e9b04a', office = P.office || '#d9dde3', glass = '#9fd0ea', glassD = '#6fa9cc';
      let s = R(0, 0, 2112, 1188, P.sky) + R(0, 690, 2112, 498, '#cbb48a');
      s += `<polygon points="0,1060 2112,800 2112,930 0,1188" fill="#9a8e7c"/>` + `<polygon points="0,1118 2112,858 2112,872 0,1132" fill="#e8e1d2" opacity="0.7"/>`;
      // geometry helpers: box faces; right face (w axis, up-right) point F; left face (d axis, down-right) point L; roof R
      const poly = (pts, c, extra = '') => `<polygon points="${pts.map((p) => p.map((v) => v.toFixed(1)).join(',')).join(' ')}" fill="${c}" ${extra}/>`;
      const box = (x, y, w, d, h, c) => {
        const F = (u, v) => [x + d + u, y + d * 0.5 - u * 0.5 + v], L = (q, v) => [x + q, y + q * 0.5 + v], Rf = (u, q) => [x + u + q, y - u * 0.5 + q * 0.5];
        const out = poly([Rf(0, 0), Rf(w, 0), Rf(w, d), Rf(0, d)], shade(c, 1.12)) + poly([L(0, 0), L(d, 0), L(d, h), L(0, h)], shade(c, 0.8)) + poly([F(0, 0), F(w, 0), F(w, h), F(0, h)], c);
        return { s: out, F, L, Rf, poly };
      };
      const cyl = (cx, top, r, h, c, stripes) => {
        let o = R(cx - r, top, 2 * r, h, c) + R(cx, top, r, h, shade(c, 0.85)) + `<ellipse cx="${cx}" cy="${top + h}" rx="${r}" ry="${r * 0.5}" fill="${shade(c, 0.85)}"/>`;
        if (stripes) for (let k = 0; k < 3; k++) o += R(cx - r, top + 14 + k * 56, 2 * r, 20, '#e52521') + R(cx, top + 14 + k * 56, r, 20, '#c21d1a');
        return o + `<ellipse cx="${cx}" cy="${top}" rx="${r}" ry="${r * 0.5}" fill="${shade(c, 1.1)}"/><ellipse cx="${cx}" cy="${top}" rx="${r * 0.62}" ry="${r * 0.3}" fill="#4a5162"/>`;
      };
      // the buildings are drawn in a group scaled to fit the frame with the ground still full-bleed
      s += `<g transform="translate(${P.facX ?? 252} ${P.facY ?? 27}) scale(${P.facS ?? 0.82})">`;
      // storage tanks (back left)
      s += cyl(300, 470, 70, 250, '#cfd6df') + cyl(450, 500, 56, 220, '#b9c3cf');
      // chimneys behind the hall + smoke
      s += cyl(820, 170, 34, 330, '#eef1f4', true) + cyl(980, 230, 28, 260, '#eef1f4', true);
      for (const [cx, cy] of [[820, 160], [980, 222]]) for (let k = 0; k < 4; k++) s += `<circle cx="${cx}" cy="${cy}" r="${cx > 900 ? 34 : 42}" fill="#f4f6f8" class="smoke" data-k="${k}"/>`;
      // main hall
      const hx = 470, hy = 690, hw = 760, hd = 280, hh = 300, H = box(hx, hy, hw, hd, hh, hall);
      s += H.s;
      // sawtooth roof: 6 teeth, drawn back to front; glass faces the viewer
      const n = 6, tw = hw / n, th = 70;
      for (let k = n - 1; k >= 0; k--) {
        const u0 = k * tw, u1 = (k + 1) * tw, up = (p) => [p[0], p[1] - th];
        s += poly([H.Rf(u0, 0), H.Rf(u1, 0), H.Rf(u1, hd), H.Rf(u0, hd)].map((p) => p), shade(hall, 1.12));
        s += poly([up(H.Rf(u0, 0)), up(H.Rf(u0, hd)), H.Rf(u1, hd), H.Rf(u1, 0)], shade(hall, 1.02));
        s += poly([H.Rf(u0, 0), H.Rf(u0, hd), up(H.Rf(u0, hd)), up(H.Rf(u0, 0))], glass) + poly([H.Rf(u0, hd * 0.5), H.Rf(u0, hd), up(H.Rf(u0, hd)), up(H.Rf(u0, hd * 0.5))], glassD);
      }
      // front facade: window band, roller door, gear sign; left face: small door + vents
      for (let k = 0; k < 9; k++) { const u = 30 + k * 82; s += poly([H.F(u, 40), H.F(u + 60, 40), H.F(u + 60, 100), H.F(u, 100)], glass) + poly([H.F(u + 30, 40), H.F(u + 60, 40), H.F(u + 60, 100), H.F(u + 30, 100)], glassD); }
      s += poly([H.F(420, 150), H.F(620, 150), H.F(620, hh), H.F(420, hh)], '#7f8ba0');
      for (let k = 0; k < 7; k++) s += poly([H.F(420, 160 + k * 20), H.F(620, 160 + k * 20), H.F(620, 168 + k * 20), H.F(420, 168 + k * 20)], '#6b768a');
      s += poly([H.F(410, 132), H.F(630, 132), H.F(630, 148), H.F(410, 148)], '#e52521');
      const g = H.F(220, 200), gx = g[0], gy = g[1];
      s += `<g transform="translate(${gx.toFixed(0)} ${gy.toFixed(0)}) matrix(1,-0.5,0,1,0,0)">` +
        Array.from({ length: 8 }, (_, i) => `<rect x="-11" y="-62" width="22" height="26" rx="4" fill="#ffffff" transform="rotate(${i * 45})"/>`).join('') +
        `<circle r="44" fill="#ffffff"/><circle r="18" fill="${hall}"/></g>`;
      for (let k = 0; k < 3; k++) s += poly([H.L(40 + k * 70, 60), H.L(90 + k * 70, 60), H.L(90 + k * 70, 90), H.L(40 + k * 70, 90)], shade(hall, 0.65));
      s += poly([H.L(150, 170), H.L(210, 170), H.L(210, 300), H.L(150, 300)], '#5c6477');
      // office block (front right)
      const O = box(1320, 860, 330, 200, 330, office);
      s += O.s;
      for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) { const u = 22 + c * 62, v = 30 + r * 72; s += poly([O.F(u, v), O.F(u + 44, v), O.F(u + 44, v + 44), O.F(u, v + 44)], c % 2 ? glassD : glass); }
      for (let r = 0; r < 4; r++) s += poly([O.L(40, 30 + r * 72), O.L(160, 30 + r * 72), O.L(160, 74 + r * 72), O.L(40, 74 + r * 72)], shade(office, 0.6));
      // truck at the loading door
      const T = box(1230, 1000, 200, 90, 110, '#4689b3');
      s += T.s + box(1190, 1060, 60, 90, 80, '#e52521').s;
      return s + '</g>';
    },
    textured(P) {
      const c = P.color || '#2b2a9b', r = rng(P.seed || 2);
      let s = R(0, 0, 2112, 1188, c);
      // sun-ray glow: 20 light wedges radiating from (P.rayX, P.rayY) (default centre), fading out with distance, plus a
      // soft core glow; the wedge group (.rays) turns slowly via IL.Fx.ambient. P.rays === false turns it off.
      if (P.rays !== false) {
        const cx = P.rayX ?? 1056, cy = P.rayY ?? 594, gid = 'ilr' + (++GID), cid = 'ilc' + (++GID), n = 20, Rr = 1700;
        // glow metal: gold or silver, picked at random but seeded by the shot's colour + seed (repeatable renders);
        // force one with P.glow = 'gold' | 'silver'
        const GLOW = { gold: ['#ffd66b', '#f5a623', '#fff1c2'], silver: ['#e9eef5', '#b8c2cf', '#ffffff'] };
        const pick = P.glow || ((parseInt(c.slice(1), 16) + (P.seed || 2) * 7919) % 2 ? 'gold' : 'silver');
        const [g1, g2, g0] = GLOW[pick] || GLOW.gold;
        s += `<defs><radialGradient id="${gid}" gradientUnits="userSpaceOnUse" cx="${cx}" cy="${cy}" r="${Rr}"><stop offset="0" stop-color="${g1}" stop-opacity="0.3"/><stop offset="0.5" stop-color="${g2}" stop-opacity="0.08"/><stop offset="1" stop-color="${g2}" stop-opacity="0"/></radialGradient>` +
          `<radialGradient id="${cid}" gradientUnits="userSpaceOnUse" cx="${cx}" cy="${cy}" r="820"><stop offset="0" stop-color="${g0}" stop-opacity="0.5"/><stop offset="0.35" stop-color="${g1}" stop-opacity="0.22"/><stop offset="1" stop-color="${g2}" stop-opacity="0"/></radialGradient><filter id="${gid}b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="${P.raySoft ?? 26}"/></filter></defs>`;
        let w = '';
        for (let i = 0; i < n; i++) { const a0 = (i / n) * 2 * Math.PI, a1 = a0 + Math.PI / n;
          w += `<path d="M${cx} ${cy} L${(cx + Math.cos(a0) * Rr).toFixed(0)} ${(cy + Math.sin(a0) * Rr).toFixed(0)} L${(cx + Math.cos(a1) * Rr).toFixed(0)} ${(cy + Math.sin(a1) * Rr).toFixed(0)} Z"/>`; }
        // soft glow: blurred wedges (P.raySoft = blur px, default 26) under a wide, gentle core
        s += `<g filter="url(#${gid}b)"><g class="rays" data-cx="${cx}" data-cy="${cy}" fill="url(#${gid})">${w}</g></g>` + `<circle cx="${cx}" cy="${cy}" r="820" fill="url(#${cid})"/>`;
      }
      // brush streaks drift sideways (class amb + data-vx px/s, animated by IL.Fx.ambient) so the backdrop never holds
      for (let i = 0; i < 30; i++) { const vx = (i % 2 ? 1 : -1) * (35 + r() * 70);
        s += R(r() * 2300 - 300, r() * 1188, 160 + r() * 520, 30 + r() * 26, shade(c, 0.84 + r() * 0.08), 20, `class="amb" data-vx="${vx.toFixed(1)}"`); }
      return s;
    },
    gradient(P) {
      const gid = 'ilg' + (++GID);
      return `<defs><radialGradient id="${gid}" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="${P.c1 || '#e4f0f5'}"/><stop offset="1" stop-color="${P.c2 || '#8fbad0'}"/></radialGradient></defs>` + R(0, 0, 2112, 1188, `url(#${gid})`)
        + Array.from({ length: 8 }, (_, i) => { const r = rng((P.seed || 3) + i); const rad = 70 + r() * 150;
          return `<circle cx="${(r() * 2112).toFixed(0)}" cy="${(r() * 1188).toFixed(0)}" r="${rad.toFixed(0)}" fill="#ffffff" opacity="${(0.14 + r() * 0.12).toFixed(2)}" class="amb" data-vx="${((i % 2 ? 1 : -1) * (25 + r() * 45)).toFixed(1)}" data-vy="${(-10 - r() * 25).toFixed(1)}"/>`; }).join('');
    },
    vault(P) {
      let s = R(0, 0, 2112, 1188, '#f2a97a') + R(0, 900, 2112, 288, '#e07a5a');
      for (let c = 0; c < 3; c++) for (let r = 0; r < 7; r++) { s += R(60 + c * 150, 80 + r * 110, 130, 96, '#c9cdd3', 6) + `<circle cx="${100 + c * 150}" cy="${128 + r * 110}" r="10" fill="#8a9099"/>`; }
      s += `<circle cx="1150" cy="560" r="330" fill="#a9afb8"/><circle cx="1150" cy="560" r="270" fill="#2b2d33"/><circle cx="1150" cy="560" r="300" fill="none"/>`;
      return s;
    },
  };

  function mount(parent, name, opts = {}) {
    const p = typeof parent === 'string' ? document.querySelector(parent) : parent;
    // idempotent: HyperFrames may run a scene script more than once; a second set would hide under the first and
    // receive all the new tweens (ambient drift would animate an invisible copy)
    p.querySelectorAll(':scope > svg.il-set').forEach((e) => e.remove());
    const P = Object.assign({}, D, opts);
    const svg = `<svg class="il-set" viewBox="0 0 2112 1188" width="2112" height="1188" style="position:absolute;left:${-BX}px;top:${-BY}px">${(SETS[name] || SETS.gradient)(P)}</svg>`;
    p.insertAdjacentHTML('afterbegin', svg);   // always the bottom layer: static html, cards and cutouts sit above it
    return p.firstElementChild;
  }
  IL.Sets = { mount, SETS, D, plant, monitor };
})();
