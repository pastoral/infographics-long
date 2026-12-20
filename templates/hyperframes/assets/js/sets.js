/* infographic-long — lineless flat-vector sets (window.IL.Sets), 1920x1080, 2-tone, no strokes.
 *   IL.Sets.mount(parentEl, name, opts)  -> appends <svg class="il-set"> (full frame, slightly oversized for camera moves)
 *   names: office, trading_floor, living_room, bank_exterior, government, city_skyline, data_center, podium_hall,
 *          boardroom, street, factory_iso, textured, gradient, vault
 *   opts: palette overrides {wall, wall2, floor, floor2, sky, accent, dark, dark2}, seed, color (textured), night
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
      let s = R(0, 0, 2112, 1188, P.sky) + R(0, 700, 2112, 488, '#c9b48d');
      const box = (x, y, w, d, h, c) => {
        const top = `${x},${y} ${x + w},${y - w * 0.5} ${x + w + d},${y - w * 0.5 + d * 0.5} ${x + d},${y + d * 0.5}`;
        const left = `${x},${y} ${x + d},${y + d * 0.5} ${x + d},${y + d * 0.5 + h} ${x},${y + h}`;
        const right = `${x + d},${y + d * 0.5} ${x + w + d},${y - w * 0.5 + d * 0.5} ${x + w + d},${y - w * 0.5 + d * 0.5 + h} ${x + d},${y + d * 0.5 + h}`;
        return `<polygon points="${top}" fill="${shade(c, 1.15)}"/><polygon points="${left}" fill="${c}"/><polygon points="${right}" fill="${shade(c, 0.8)}"/>`;
      };
      s += box(500, 560, 420, 300, 260, '#e9b04a') + box(1100, 520, 360, 260, 200, '#d9dde3') + box(1420, 700, 220, 200, 140, '#4689b3');
      s += R(780, 200, 60, 260, '#b7bcc3') + R(810, 200, 30, 260, '#9ea4ab') + [0, 1, 2, 3].map((k) => `<circle cx="810" cy="190" r="46" fill="#eef1f4" class="smoke" data-k="${k}"/>`).join('');
      return s;
    },
    textured(P) {
      const c = P.color || '#2b2a9b', r = rng(P.seed || 2);
      let s = R(0, 0, 2112, 1188, c);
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
