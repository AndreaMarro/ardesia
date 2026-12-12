import { posizionaEtichetta } from './etichette.js';
import { esc } from '../ui.js';
import { n, waveMillimetres } from './misure.js';
const purple = '#623eaa',
  green = '#157474',
  red = '#ae4745',
  dark = '#343044',
  gold = '#b07828';
const path = (d, c = dark, dash = false) =>
  `<path d="${d}" fill="none" stroke="${c}" stroke-width="2.9" ${dash ? 'stroke-dasharray="6 4"' : ''}/>`;
const dot = (x, y, c = purple, r = 5) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c}"/>`;
const label = (x, y, t) => `<text x="${x}" y="${y}">${esc(t)}</text>`;
// The wave tank uses an ivory probe with a surrounding ring in its 3D views.
const waveProbe = (x, y) =>
  `<circle cx="${x}" cy="${y}" r="5" fill="#fff4d5" stroke="${green}" stroke-width="2.5"/>` +
  label(x + 7, y < 28 ? y + 18 : y - 5, 'P');
const box = (x, y, w, h, c) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" stroke="${dark}"/>`;
function arrow(x, y, X, Y, c = dark) {
  const length = Math.hypot(X - x, Y - y);
  if (length < 0.1) return '';
  const a = Math.atan2(Y - y, X - x),
    head = Math.min(9, 0.3 * length);
  return path(
    `M${x} ${y} L${X} ${Y} m${-head * Math.cos(a - 0.45)} ${-head * Math.sin(a - 0.45)} L${X} ${Y} l${-head * Math.cos(a + 0.45)} ${-head * Math.sin(a + 0.45)}`,
    c,
  );
}
function capillaryPlate(p, s, t, stage, equations) {
  const left = 58,
    right = 398,
    axis = 98;
  const radius = 17 * p.r;
  const y = (ratio) => axis - radius * ratio;
  const x = (ratio, initial = 0) => left + (right - left) * equations.tracerFraction(s, ratio, t, initial);
  let plate =
    '<g aria-label="Pareti del capillare">' +
    path(`M${left} ${y(1)} H${right} M${left} ${y(-1)} H${right}`, green) +
    '</g>' +
    path(`M33 ${y(1)} h10 M38 ${y(1)} V${axis} M33 ${axis} h10`, dark) +
    label(24, 19, 'R = ' + n(p.r) + ' mm') +
    label(294, 19, 'L = ' + n(p.length) + ' cm');
  if (stage < 0) return plate;
  if (!s.laminar) return plate + label(26, 188, 'Re = ' + n(s.re) + ' · fuori dal regime laminare');
  if (stage < 1) return plate;

  const vmax = equations.velocity(s, 0);
  const profileX = (ratio) => 215 + (82 * equations.velocity(s, ratio)) / vmax;
  plate += label(135, 19, 'v/v(0) · da 0 a 1') + label(9, 64, '+ξ ↑');
  plate += path(
    Array.from({ length: 33 }, (_, i) => {
      const h = i / 16 - 1;
      return (i ? 'L' : 'M') + profileX(h) + ' ' + y(h);
    }).join(' '),
    purple,
  );
  for (const h of [-0.75, 0, 0.75]) plate += arrow(215, y(h), profileX(h), y(h), purple);
  const probe = p.probe ?? 0.5;
  plate += path(`M${left} ${y(probe)} H${right}`, red, true);
  for (const h of [-1, -0.5, 0, 0.8, 1]) {
    for (const initial of [0.12, 0.46, 0.79]) {
      plate += dot(x(h, initial), y(h), h === 0 ? gold : green, Math.min(3.5, radius * 0.17));
    }
  }
  return (
    plate +
    '<g aria-label="Tracciante della sonda">' +
    dot(x(probe), y(probe), red, 5) +
    '</g>' +
    label(25, 188, 'Sonda · ξ/R = ' + n(probe) + ' · v = ' + n(equations.velocity(s, probe)) + ' m/s') +
    label(313, 188, 'v(R) = 0 m/s')
  );
}
export function drawing(model, p, s, t, stage, title, projection = 'top', equations) {
  let d = '';
  let description = 'Schema di ' + title;
  const reveal = stage >= 0;
  if (model === 'piano') {
    const cos = Math.cos(s.theta), sin = Math.sin(s.theta);
    const center = 303, midY = 95, pixelsPerMetre = 32;
    const at = (metres) => [center + pixelsPerMetre * metres * cos, midY - pixelsPerMetre * metres * sin];
    const left = at(-2.4), right = at(2.4), base = left[1] + 10;
    const [x, y] = at(0.5 * s.a * Math.min(t, s.duration) ** 2);
    d = path(`M${left[0]} ${left[1]} L${right[0]} ${right[1]} V${base} H${left[0]} Z`);
    for (const mark of [-1, 0, 1]) {
      const [u, v] = at(mark);
      d += path(`M${u} ${v} l${4 * sin} ${4 * cos}`);
    }
    d += dot(x, y, green, 5);
    if (reveal) {
      const scale = 42 / Math.max(s.weight, Math.abs(p.F));
      const normalX = x - scale * s.normal * sin, normalY = y - scale * s.normal * cos;
      const friction = s.rest ? 'Attrito statico' : 'Attrito dinamico';
      description += '. Verso monte positivo. ' + friction + ' ' + n(s.friction) +
        ' N; componente del peso ' + n(s.parallel) + ' N.';
      d += arrow(x, y, x, y + scale * s.weight, red) + label(x + 5, y + scale * s.weight + 9, 'P') +
        arrow(x, y, normalX, normalY, green) + label(normalX + 4, normalY - 5, 'N') +
        arrow(x, y, x + scale * s.parallel * cos, y - scale * s.parallel * sin, purple);
      // Signed horizontal rows are projections on the uphill axis. Their lengths
      // use the same force scale as P and N in the rail view.
      const row = (height, name, value, color) =>
        label(12, height + 5, name) + path(`M181 ${height - 5} v10`, dark) +
        arrow(181, height, 181 + scale * value, height, color);
      d += label(12, 24, 'Lungo il piano · monte →') +
        row(54, 'Peso P∥', s.parallel, dark) +
        row(83, friction, s.friction, dark) +
        row(112, 'Applicata F', p.F, gold) +
        label(12, 151, 'Forze in scala comune') +
        label(12, 177, 'Guida: 1 m fra tacche');
      d = '<g class="incline-forces">' + d + '</g>';
    }
  } else if (model === 'volo') {
    // Orthogonal section through the launch direction. Both axes have the same metres-per-pixel scale.
    const left = 60,
      ground = 143,
      scale = s.duration ? Math.min(s.range > 0 ? 296 / s.range : Infinity, 93 / s.peak) : 90,
      h = (distance) => left + scale * distance,
      v = (height) => ground - scale * height;
    const target = 78 / scale,
      decade = 10 ** Math.floor(Math.log10(target)),
      tick = decade * (target >= 5 * decade ? 5 : target >= 2 * decade ? 2 : 1);
    d = arrow(left, ground, 405, ground) + arrow(left, ground, left, 24) +
      label(7, 30, 'y (m)') + label(42, 159, '0') +
      label(9, 185, 'd (m) · distanza sul piano xz dalla partenza') +
      label(9, 207, 'd = √(x² + z²) · x = d cos β · z = d sen β');
    for (let i = 1; h(i * tick) < 389; i++) {
      const x = h(i * tick);
      d += path(`M${x} ${ground} v5`) +
        `<text x="${x}" y="163" text-anchor="middle">${esc(n(i * tick))}</text>`;
    }
    for (let i = 1; v(i * tick) > 40; i++) {
      const y = v(i * tick);
      d += path(`M${left} ${y} h-5`) +
        `<text x="${left - 8}" y="${y + 4}" text-anchor="end">${esc(n(i * tick))}</text>`;
    }
    description = 'Moto parabolico nel piano del lancio. La quota y e la distanza sul piano xz dalla partenza, d = √(x² + z²), sono espresse in metri.';
    if (reveal) {
      const q = equations.sample(s, t),
        distance = Math.hypot(q.x, q.z),
        x = h(distance),
        y = v(q.y),
        gain = 35 / p.speed,
        horizontal = Math.hypot(s.vx, s.vz) * gain,
        vertical = -q.vy * gain;
      // The midpoint of this quadratic Bézier has height s.peak at half the flight time.
      d += path(`M${left} ${ground} Q${h(s.range / 2)} ${v(2 * s.peak)} ${h(s.range)} ${ground}`, purple);
      if (stage >= 2) d += path(`M${x} ${y} h${horizontal} v${vertical}`, purple, true);
      if (stage >= 1) d += arrow(x, y, x + horizontal, y + vertical, green) + arrow(x, y, x, y + 24, red);
      d += dot(x, y, gold, 5) +
        label(84, 19, 'Curva del volo · pallina a t = ' + n(t) + ' s');
      description += ' All’istante ' + n(t) + ' s la pallina è a d = ' + n(distance) + ' m e y = ' + n(q.y) + ' m.';
    }
    return `<svg class="bench-diagram" viewBox="0 0 430 218" role="img" aria-label="${esc(description)}">${d}</svg>`;
  } else if (model === 'stevino') {
    const metres = 59, surface = 39, bottom = surface + 2 * metres;
    const ax = 226 + metres * s.A.x, bx = 226 + metres * s.B.x;
    const y = surface + metres * s.A.depth;
    d = box(147, surface, 170, bottom - surface, '#afd9d7') +
      path(`M147 28 V${bottom} H317 V28`) + label(190, 18, 'superficie · h = 0');
    if (reveal)
      d +=
        path(`M137 ${surface} h-10 M132 ${surface} V${y} M137 ${y} h-10`, dark) +
        label(30, (surface + y) / 2 + 5, 'h = ' + n(s.A.depth) + ' m') +
        path(`M${ax} ${y} H${bx}`, green, true) + dot(ax, y, gold) + dot(bx, y, purple) +
        label(ax - 12, y - 6, 'A') + label(bx + 7, y - 6, 'B') +
        label(147, 183, 'Distanza A–B = ' + n(s.B.x - s.A.x) + ' m');
    description += '. Profondità ' + n(s.A.depth) + ' m, distanza orizzontale A–B ' + n(s.B.x-s.A.x) + ' m.';
    return `<svg class="bench-diagram" viewBox="15 0 315 198" role="img" aria-label="${esc(description)}">${d}</svg>`;
  } else if (model === 'tubo') {
    d = capillaryPlate(p, s, t, stage, equations);
  } else if (model === 'gas') {
    const volume = s.instant?.V ?? p.V;
    const Y = (litres) => 155 - 20 * litres;
    const y = Y(volume);
    d =
      path('M124 28 V156 H299 V28') +
      box(126, y, 171, 155 - y, '#ebcf99') +
      box(123, y - 6, 177, 7, '#897693') +
      path(`M211 ${y - 6} V18`);
    if (reveal) {
      description = `Cilindro a sezione costante. Volume iniziale ${n(s.start)} L, finale ${n(s.end)} L e attuale ${n(volume)} L.`;
      d += path(`M104 ${Y(s.start)} H124`, green) +
        label(12, Y(s.start) + 4, 'Vᵢ = ' + n(s.start) + ' L') +
        path(`M299 ${Y(s.end)} H320`, purple) +
        label(325, Y(s.end) + 4, 'Vf = ' + n(s.end) + ' L') +
        label(139, 181, 'V(t) = ' + n(volume) + ' L');
      if (stage >= 1) d += arrow(247, y + 18, 247, y + 1, purple);
    }
  } else if (model === 'induzione') {
    const q = s.instant,
      gap = s.closed ? 0 : 13;
    d =
      path('M305 ' + (99 - gap) + ' A84 64 0 1 0 305 ' + (100 + gap), gold) +
      label(18, 25, 'Vista dalla punta di +n');
    if (reveal) {
      const symbol = Math.abs(q.B) < 1e-9 ? '0' : q.B > 0 ? '⊙' : '⊗';
      for (const x of [195, 225, 255]) for (const y of [84, 108, 132]) d += label(x, y, symbol);
      d += label(15, 175, 'B = ' + n(q.B) + ' T') + label(288, 175, s.closed ? 'Chiuso · 5 Ω' : 'Aperto');
      if (s.closed && s.current)
        d += arrow(222 + Math.sign(s.current) * 15, 36, 222 - Math.sign(s.current) * 15, 36, red);
      d += label(307, 59, 'ε = ' + n(q.emf) + ' V');
    }
  } else if (model === 'calore') {
    const tint = (v) => `color-mix(in srgb-linear, #4378a0, #e66c42 ${v}%)`;
    d =
      box(68, 64, 38, 69, tint(p.left)) +
      box(106, 75, 210, 48, '#e4d6b6') +
      box(316, 64, 38, 69, tint(p.right)) +
      label(45, 28, 'T₁ = ' + p.left + ' °C') +
      label(285, 28, 'T₂ = ' + p.right + ' °C') +
      arrow(106, 151, 316, 151) + label(323, 155, '+x') +
      label(117, 177, 'L = ' + n(p.L) + ' cm');
    if (reveal) {
      description = `L’asse x va da T₁ (${n(p.left)} °C) a T₂ (${n(p.right)} °C). Gradiente ${n(s.gradient)} K/m. Densità di flusso ${n(s.flux)} W/m².`;
      d += label(222, 177, 'dT/dx = ' + n(s.gradient) + ' K/m');
    }
    if (stage >= 1) {
      d += label(160, 61, s.flux ? 'Flusso' : 'Flusso nullo');
      if (s.flux) d += arrow(s.flux > 0 ? 146 : 274, 99, s.flux > 0 ? 274 : 146, 99, green);
    }
  } else if (model === 'campo') {
    // The positions share a spatial scale. The vectors in P use their own common field scale.
    const map = ([x, y]) => [103 + 29 * x, 96 - 29 * y];
    d = arrow(23, 96, 182, 96, '#9b939e') + arrow(103, 166, 103, 28, '#9b939e') +
      label(184, 99, 'x') + label(110, 30, 'y') +
      path('M17 163 v5 h29 v-5') + label(18, 185, '1 m');
    const markers = s.sources.flatMap((source, i) => source.q ? [{
      xy: map(source.pos), name: (source.q > 0 ? '+' : '−') + (i ? 'q₂' : 'q₁'),
      color: source.q > 0 ? red : purple, radius: 7,
    }] : []);
    markers.push({ xy: map(s.probe), name: 'P', color: gold, radius: 4 });
    const occupied = markers.map(({xy: [x, y], radius}) => ({x, y, w: 2 * radius, h: 2 * radius}));
    for (const {xy: [x, y], color, radius} of markers) d += dot(x, y, color, radius);
    for (const {xy: [x, y], name} of markers) {
      const box = posizionaEtichetta(x, y - 16, name === 'P' ? 12 : 28, 17, 194, 158, occupied);
      d += `<text x="${box.x}" y="${box.y + 5}" text-anchor="middle">${esc(name)}</text>`;
    }
    description = 'Proiezione delle posizioni sul piano x–y. La sonda P misura il campo in tre dimensioni.';
    if (reveal && s.reading) {
      const vectors = [...s.reading.contributions, s.reading.E],
        scale = 18 / Math.max(1, ...vectors.map(e => Math.hypot(...e)));
      d += label(207, 20, 'Campo in P · proiezione x–y');
      for (const [i, v] of vectors.entries()) {
        if (i === 2 && stage < 1) continue;
        const cy = 44 + i * 40, magnitude = Math.hypot(...v), name = ['E₁', 'E₂', 'E'][i];
        d += dot(236, cy, dark, 2) +
          arrow(236, cy, 236 + scale * v[0], cy - scale * v[1], [gold, purple, green][i]) +
          label(270, cy + 5, '|' + name + '| = ' + n(magnitude) + ' N/C');
        if (v[0] === 0 && v[1] === 0 && v[2] !== 0) d += label(229, cy + 5, v[2] > 0 ? '⊙' : '⊗');
        description += ' ' + name + ' ha componenti x, y e z di ' + v.map(n).join(' / ') + ' N/C.';
      }
      if (stage >= 1) d += label(209, 157, 'Fuori piano · E𝓏 = ' + n(s.reading.E[2]) + ' N/C');
      d += label(209, 181, '⊙ esce dal piano · ⊗ entra');
    } else if (reveal) d += label(207, 76, 'Campo indefinito in P');
  } else if (model === 'circuito') {
    d =
      path('M188 154 H61 V48 H135 M294 48 H357 V154 H235') +
      path('M201 135 V172 M222 144 V165 M188 154 H201 M222 154 H235') +
      label(195, 188, '+') + label(216, 188, '−');
    if (p.mode === 'Serie')
      d +=
        box(135, 37, 64, 21, '#c6b5e4') +
        path('M199 48 H231') +
        box(231, 37, 63, 21, '#eccb95') +
        label(147, 30, 'R₁') +
        label(244, 30, 'R₂');
    else
      d +=
        path('M135 48 H177 M246 48 H294 M61 99 H177 M246 99 H357') +
        box(177, 37, 69, 21, '#c6b5e4') +
        box(177, 88, 69, 21, '#eccb95') +
        label(184, 30, 'R₁') +
        label(185, 82, 'R₂');
    if (stage >= 1) {
      d += label(79, 35, n(s.I1) + ' A');
      if (p.U) d += arrow(84, 48, 120, 48, red);
      if (p.mode === 'Parallelo') {
        d += label(79, 86, n(s.I2) + ' A');
        if (p.U) d += arrow(84, 99, 120, 99, red);
      }
    }
    if (stage >= 2 && p.mode === 'Parallelo')
      d += dot(61, 99, dark, 4) + label(42, 105, 'A') + dot(357, 99, dark, 4) + label(368, 105, 'B');
    description = 'Schema in ' + p.mode.toLowerCase() + ' con il polo positivo a sinistra e il negativo a destra.';
    if (stage >= 1)
      description += ' Corrente convenzionale in R₁ di ' + n(s.I1) + ' A e in R₂ di ' + n(s.I2) + ' A.';
  } else if (model === 'lente') {
    const k = 2.7, O = 188, y = 93;
    // The 3D bench uses 0.46 vertical units and 0.06 horizontal units per cm.
    const H = k * 0.46 / 0.06;
    const X = (cm) => O + k * cm;
    const finite = Number.isFinite(s.q);
    const imageVisible = finite && X(s.q) >= 12 && X(s.q) <= 406 &&
      y - s.m * H > 24 && y - s.m * H < 139 && (s.q < 0 || s.q <= p.screen + 0.05);
    const status = !finite ? 'Raggi paralleli · q = ∞' :
      (s.q < 0 ? 'Virtuale' : 'Reale') + ' · q = ' + n(s.q) + ' cm';
    description = `Lente a x = 0. Luce verso +x. Focale ${n(p.f)} cm, oggetto a −${n(p.p)} cm e schermo a +${n(p.screen)} cm.`;
    d = arrow(12, y, 407, y, '#998b95') +
      path('M188 29 Q174 93 188 139 Q202 93 188 29', purple) +
      arrow(X(-p.p), y, X(-p.p), y - H, gold) +
      path(`M${X(p.screen)} 31 V139`, green);
    if (reveal) {
      for (const [pos, name] of [[-p.f, 'F'], [p.f, 'F′']]) {
        d += dot(X(pos), y, purple, 3) + label(X(pos) - 5, y + 20, name);
      }
      d += label(O - 13, 23, 'O') + label(X(p.screen) + 5, 43, 'S');
      if (stage >= 1) {
        let rays = path(`M${X(-p.p)} ${y-H} H${O} L${X(p.screen)} ${y-H+H*p.screen/p.f}`, gold) +
          path(`M${X(-p.p)} ${y-H} L${X(p.screen)} ${y+H*p.screen/p.p}`, green);
        if (stage >= 2 && s.q < 0) {
          rays += path(`M${O} ${y-H} L${X(s.q)} ${y-s.m*H} L${O} ${y}`, purple, true);
        }
        if (stage >= 2 && imageVisible) rays += arrow(X(s.q), y, X(s.q), y-s.m*H, red);
        d += '<svg x="12" y="24" width="395" height="115" viewBox="12 24 395 115" overflow="hidden">' + rays + '</svg>';
      }
      d += label(12, 160, 'O = 0 · F′ = +' + n(p.f) + ' cm') +
        label(230, 160, 'Schermo S = +' + n(p.screen) + ' cm');
      d += label(12, 186, stage >= 2 ? status : '+x verso destra') +
        label(230, 186, 'Verticale ×7,7');
      if (stage >= 2) description += ' ' + status + '.';
    }
  } else if (model === 'onde' && projection !== 'top') {
    const baseline = 102;
    d =
      path('M30 40 V155 M30 102 H405') + label(8, 23, 'y (mm)') + label(4, 51, '+4') + label(6, 156, '−4');
    if (projection === 'section') {
      const xMin = -1.2;
      const xMax = 1.2;
      const X = (x) => 30 + 369 * (x - xMin) / (xMax - xMin);
      const Y = (metres) => baseline - 13000 * metres;
      const profile = Array.from({ length: 91 }, (_, i) => {
        const x = xMin + i * (xMax - xMin) / 90;
        const height = equations.displacement(s, equations.coefficients(s, x, p.z), t);
        return (i ? 'L' : 'M') + X(x) + ' ' + Y(height);
      });
      d += path(profile.join(' '), green);
      d += path('M30 158 H399') + label(13, baseline + 4, '0');
      for (const [x, text] of [[xMin, '−1,2'], [0, '0'], [xMax, '+1,2']]) {
        d += path(`M${X(x)} 158 v4`) + label(X(x) - 8, 177, text);
      }
      description = `Profilo dell’onda a z = ${n(p.z)} m, da x = −1,2 m a +1,2 m. Sonda P a x = ${n(p.x)} m, spostamento ${waveMillimetres(1000 * s.instant.y)} mm.`;
      const probeY = Y(s.instant.y);
      d += waveProbe(X(p.x), probeY);
      d += label(110, 195, 'x (m) · sezione a z = ' + n(p.z) + ' m');
    } else {
      for (const [i, value] of [s.instant.first, s.instant.second, s.instant.y].entries()) {
        const x = 100 + i * 100,
          y = baseline - 13000 * value;
        d +=
          arrow(x, baseline, x, y, [gold, purple, green][i]) +
          dot(x, y, [gold, purple, green][i], 4) +
          label(x - 18, 180, ['S₁', 'S₂', 'Somma'][i]);
      }
    }
  } else {
    const scale = 105, centerX = 212, centerZ = 97;
    const px = centerX + p.x * scale, pz = centerZ + p.z * scale;
    const xmin = centerX - 1.2 * scale, xmax = centerX + 1.2 * scale;
    const zmin = centerZ - 0.8 * scale, zmax = centerZ + 0.8 * scale;
    // The top camera looks towards the origin with +z down and +x right.
    let fronts = '', paths = '', markers = '';
    for (const [i, x] of [centerX - p.d * scale / 2, centerX + p.d * scale / 2].entries()) {
      if (reveal) {
        const phase = (((t * p.f - (i ? p.phase / 360 : 0)) % 1) + 1) % 1;
        const corner = Math.hypot(Math.max(x - xmin, xmax - x), zmax - centerZ);
        for (let j = 0; (j + phase) * s.lambda * scale <= corner; j++) {
          const r = (j + phase) * s.lambda * scale;
          fronts += `<circle cx="${x}" cy="${centerZ}" r="${r}" fill="none" stroke="${i ? purple : gold}" stroke-width="1.5" ${i ? 'stroke-dasharray="2 2"' : ''} opacity=".7"/>`;
        }
        paths += path(`M${x} ${centerZ} L${px} ${pz}`, green, true);
      }
      markers += dot(x, centerZ, i ? purple : gold) + label(x - 10, centerZ - 12, i ? 'S₂' : 'S₁');
    }
    d = `<svg x="${xmin}" y="${zmin}" width="${xmax-xmin}" height="${zmax-zmin}" viewBox="${xmin} ${zmin} ${xmax-xmin} ${zmax-zmin}" overflow="hidden">${fronts}</svg>`;
    d += path(`M${xmin} ${zmin} V${zmax} H${xmax}`,dark);
    for (const [x, text] of [[xmin,'−1,2'],[centerX,'0'],[xmax,'+1,2']]) {
      d += path(`M${x} ${zmax} v4`) + `<text x="${x}" y="202" text-anchor="middle">${text}</text>`;
    }
    for (const [z, text] of [[zmin,'−0,8'],[centerZ,'0'],[zmax,'+0,8']]) {
      d += path(`M${xmin} ${z} h-4`) + `<text x="${xmin-9}" y="${z+5}" text-anchor="end">${text}</text>`;
    }
    d += label(350,202,'x (m)') + label(7,70,'z (m)') + paths + markers + waveProbe(px,pz);
    description = `Pianta delle onde. Sonda P a x = ${n(p.x)} m e z = ${n(p.z)} m.`;
    if (reveal) {
      const reading = 'Spostamento ' + waveMillimetres(1000 * s.instant.y) + ' mm';
      const amplitude = 'Ampiezza ' + waveMillimetres(1000 * s.envelope) + ' mm';
      d += label(18,230,reading) + label(234,230,amplitude);
      description += ' ' + reading + '. ' + amplitude + '.';
    }
    return `<svg class="bench-diagram wave-plan" viewBox="0 0 430 243" role="img" aria-label="${esc(description)}">${d}</svg>`;
  }
  return `<svg class="bench-diagram" viewBox="0 0 430 198" role="img" aria-label="${esc(description)}">${d}</svg>`;
}

// Compact constructions beside the derivation. All distances and signed quantities follow the same sample as the main instrument.
const circle = (x, y, r, color) =>
  `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="${color}" stroke-width="2"/>`;
const trace = (X, Y, color) =>
  path(
    Array.from({ length: 61 }, (_, i) => (i ? 'L' : 'M') + X(i / 60) + ' ' + Y(i / 60)).join(' '),
    color,
  );

function lancioDisegno(i, p, s, t, q) {
  if (i === 0) {
    const x = 48 + 25 * s.vx,
      z = 73 - 11 * s.vz;
    return (
      path('M48 18 V100 M34 73 H212') +
      label(195, 94, 'x') +
      label(22, 22, 'z') +
      path(`M${x} 73 V${z} H48`, gold, true) +
      arrow(48, 73, x, z, green) +
      label(225, 47, 'vₓ = ' + n(s.vx) + ' m/s') +
      label(225, 78, 'v𝓏 = ' + n(s.vz) + ' m/s')
    );
  }
  const f = s.duration ? t / s.duration : 0,
    X = (u) => 45 + 235 * u;
  if (i === 1 || i === 2) {
    const Y = (u) => 59 - 38 * (s.u ? 1 - 2 * u : 0);
    let area = '';
    if (i === 2)
      for (const [a, b, color] of [
        [0, Math.min(0.5, f), '#a5cbbc'],
        [0.5, f, '#e6bbb2'],
      ]) {
        if (b > a)
          area += `<path d="M${X(a)} 59 L${X(a)} ${Y(a)} L${X(b)} ${Y(b)} L${X(b)} 59 Z" fill="${color}"/>`;
      }
    return (
      area +
      path('M45 12 V105 M45 59 H284') +
      path(`M45 ${Y(0)} L280 ${Y(1)}`, purple) +
      dot(X(f), Y(f), green) +
      label(6, 14, 'vᵧ') +
      label(205, 105, 't (s)') +
      label(294, 45, i === 1 ? 'vᵧ (m/s)' : 'Area netta') +
      label(294, 74, i === 1 ? n(q.vy) + ' m/s' : n(q.y) + ' m')
    );
  }
  const Y = (u) => 90 - (s.peak ? 64 * 4 * u * (1 - u) : 0);
  return (
    path('M45 16 V90 H284') +
    trace(X, Y, purple) +
    dot(X(f), Y(f), green) +
    dot(X(0.5), Y(0.5), gold, 4) +
    label(5, 16, 'y (m)') +
    label(40, 112, '0') +
    label(134, 112, 'T/2') +
    label(267, 112, 'T') +
    label(298, 61, 'T = ' + n(s.duration) + ' s')
  );
}
function flussoDisegno(i, p, s, t, q, equations) {
  if (!s.laminar) return label(22, 55, 'Re = ' + n(s.re)) + label(22, 82, 'Profilo laminare fuori dominio');
  if (i === 0) {
    const distance = (h) => 48 + 213 * equations.tracerFraction(s, h, t);
    return (
      path('M48 24 H266 M48 101 H266') +
      path('M48 63 H266', green, true) +
      dot(distance(0), 63, green) +
      dot(distance(p.probe), 63 - 39 * p.probe, red) +
      label(277, 54, 'asse') +
      label(277, 80, 'ξ/R = ' + n(p.probe))
    );
  }
  if (i === 1) {
    const X = (u) => 42 + 209 * u,
      Y = (u) => 90 - 64 * (1 - u * u);
    return (
      path('M42 15 V90 H265') +
      trace(X, Y, purple) +
      dot(X(Math.abs(p.probe)), Y(p.probe), red) +
      label(4, 18, 'v') +
      label(42, 113, '0') +
      label(218, 113, 'r/R = 1') +
      label(279, 50, 'v(r) (m/s)') +
      label(279, 81, n(2 * s.mean * (1 - p.probe ** 2)))
    );
  }
  if (i === 2)
    return (
      circle(85, 61, 44, dark) +
      circle(85, 61, 27, purple) +
      circle(85, 61, 32, purple) +
      arrow(85, 61, 129, 61, gold) +
      label(150, 53, 'Anello di area 2πr dr') +
      label(150, 82, 'dQ = v(r) × 2πr dr')
    );
  return (
    arrow(40, 66, 364, 66, green) +
    label(34, 42, p.mode === 'pressure' ? 'Δp fissata' : 'Q fissata') +
    label(183, 42, 'R varia') +
    label(273, 98, p.mode === 'pressure' ? 'Q ∝ R⁴' : 'Δp ∝ 1/R⁴')
  );
}
function pistoneDisegno(i, p, s, t, q) {
  if (i === 0) {
    const Y = (v) => 98 - 13 * v;
    return (
      path('M40 14 V98 H147 V14') +
      box(41, Y(q.V), 104, 98 - Y(q.V), '#d8c697') +
      path(`M36 ${Y(s.start)} H63`, green) +
      path(`M131 ${Y(s.end)} H158`, purple) +
      label(178, 47, 'Vᵢ = ' + n(s.start) + ' L') +
      label(178, 74, 'V(t) = ' + n(q.V) + ' L') +
      label(178, 101, 'Vf = ' + n(s.end) + ' L')
    );
  }
  if (i === 1 || i === 2) {
    const lo = Math.min(s.start, s.end) * 0.85,
      hi = Math.max(s.start, s.end) * 1.12;
    const X = (v) => 47 + (215 * (v - lo)) / (hi - lo),
      Y = (v) => 95 - (78 * lo) / v;
    const area = Array.from({ length: 41 }, (_, j) => {
      const v = s.start + ((q.V - s.start) * j) / 40;
      return `L${X(v)} ${Y(v)}`;
    }).join(' ');
    return (
      (i === 2 ? `<path d="M${X(s.start)} 95 ${area} L${X(q.V)} 95 Z" fill="#dbcda1"/>` : '') +
      path('M47 15 V95 H268') +
      trace(
        (u) => X(lo + (hi - lo) * u),
        (u) => Y(lo + (hi - lo) * u),
        purple,
      ) +
      dot(X(s.start), Y(s.start), green, 4) +
      dot(X(q.V), Y(q.V), red) +
      label(3, 18, 'p (kPa)') +
      label(214, 114, 'V (L)') +
      label(277, 49, i === 1 ? 'Pressione' : 'Lavoro del gas') +
      label(277, 76, i === 1 ? n(q.pressure) + ' kPa' : n(q.work) + ' J')
    );
  }
  const x = 165,
    dx = 82 * Math.sign(q.work);
  return (
    box(130, 43, 70, 43, '#dbe8e1') +
    label(148, 70, 'gas') +
    arrow(x - 85 - dx / 2, 61, x - 85 + dx / 2, 61, gold) +
    arrow(x + 85 - dx / 2, 61, x + 85 + dx / 2, 61, green) +
    label(24, 29, 'Q = ' + n(q.work) + ' J') +
    label(217, 29, 'W = ' + n(q.work) + ' J') +
    label(143, 111, 'ΔU = 0 J')
  );
}
function bobinaDisegno(i, p, s, t, q) {
  if (i === 0 || i === 1) {
    const count = i === 0 ? 1 : 10;
    let coils = '';
    for (let j = 0; j < count; j++)
      coils += `<ellipse cx="91" cy="${72 - j * 3}" rx="53" ry="15" fill="none" stroke="${purple}" stroke-width="1.6"/>`;
    const norm = Math.max(0.5, Math.abs(s.middle - s.x), Math.abs(s.middle + s.x));
    return (
      coils +
      arrow(91, 61 + (34 * q.B) / norm, 91, 61 - (34 * q.B) / norm, green) +
      label(163, 48, i === 0 ? 'Una spira · A = 0,05 m²' : 'Dieci spire con la stessa normale') +
      label(163, 80, (i === 0 ? 'Φ = ' + n(q.flux / 10) : 'NΦ = ' + n(q.flux)) + ' Wb')
    );
  }
  if (i === 2) {
    const first = 0.5 * (s.middle - s.x),
      end = 0.5 * (s.middle + s.x),
      max = Math.max(0.25, Math.abs(first), Math.abs(end)),
      Y = (v) => 61 - (41 * v) / max;
    return (
      path('M50 13 V106 M50 61 H256') +
      path(`M50 ${Y(first)} L250 ${Y(end)}`, purple) +
      path(`M50 ${Y(first)} H250 V${Y(end)}`, gold, true) +
      dot(50 + 100 * t, Y(q.flux), green) +
      label(2, 17, 'NΦ') +
      label(47, 115, '0 s') +
      label(226, 115, '2 s') +
      label(268, 47, 'Δ(NΦ) / Δt') +
      label(268, 77, n(0.5 * s.x) + ' Wb/s')
    );
  }
  return (
    path('M101 32 H40 V90 H204 V32 H162') +
    circle(103, 32, 3, dark) +
    circle(162, 32, 3, dark) +
    path(s.closed ? 'M103 32 H162' : 'M103 32 L153 13', green) +
    (s.closed
      ? arrow(q.current > 0 ? 71 : 91, 90, q.current > 0 ? 91 : 71, 90, q.current ? red : 'transparent')
      : '') +
    label(224, 46, s.closed ? 'Chiuso · 5 Ω' : 'Aperto') +
    label(224, 72, 'ε = ' + n(q.emf) + ' V') +
    label(224, 98, 'I = ' + n(q.current) + ' A')
  );
}
function ondeDisegno(i, p, s, t, q, equations) {
  if (i === 0) {
    const k = s.k,
      x = (u) => 43 + 225 * u,
      y = (u) => 63 - 27 * Math.cos(k * u * 2 * s.lambda - s.omega * t);
    return (
      path('M43 63 H278') +
      trace(x, y, purple) +
      arrow(90, 22, 175, 22, green) +
      label(281, 45, 'λ = ' + n(s.lambda) + ' m') +
      label(281, 76, 'T = ' + n(1 / p.f) + ' s')
    );
  }
  if (i === 1) {
    const X = (x) => 142 + x * 75,
      Y = (z) => 61 - z * 52;
    return (
      path(`M${X(-p.d / 2)} 61 L${X(p.x)} ${Y(p.z)}`, gold) +
      path(`M${X(p.d / 2)} 61 L${X(p.x)} ${Y(p.z)}`, purple) +
      dot(X(p.x), Y(p.z), green) +
      label(X(p.x) + 7, Y(p.z), 'P') +
      label(X(-p.d / 2) - 9, 88, 'S₁') +
      label(X(p.d / 2) - 9, 88, 'S₂') +
      label(261, 49, 'r₁ = ' + n(s.probe.r1) + ' m') +
      label(261, 80, 'r₂ = ' + n(s.probe.r2) + ' m')
    );
  }
  if (i === 2) {
    let d = path('M36 62 H366');
    for (const [j, v] of [q.first, q.second, q.y].entries()) {
      const x = 85 + j * 108,
        y = 62 - 9500 * v;
      d +=
        arrow(x, 62, x, y, [gold, purple, green][j]) +
        dot(x, y, [gold, purple, green][j], 3) +
        label(x - 13, 113, ['y₁', 'y₂', 'Σy'][j]);
    }
    return d + label(5, 18, 'y (mm)');
  }
  const X = (u) => 42 + 220 * u,
    Y = (u) => 64 - 8500 * equations.displacement(s, s.probe, u / p.f);
  return (
    path('M42 14 V104 M42 64 H266') +
    trace(X, Y, green) +
    dot(X((t * p.f) % 1), Y((t * p.f) % 1), purple) +
    label(3, 17, 'y (mm)') +
    label(194, 114, '1 periodo') +
    label(280, 49, 'Ampiezza') +
    label(280, 79, waveMillimetres(1000 * s.envelope) + ' mm')
  );
}
const disegni = {
  volo: lancioDisegno,
  tubo: flussoDisegno,
  gas: pistoneDisegno,
  induzione: bobinaDisegno,
  onde: ondeDisegno,
};
export function disegnoPasso(key, index, p, s, t, q, title, equations) {
  return `<svg viewBox="0 0 430 122" role="img" aria-label="${esc(title)}">${disegni[key](index, p, s, t, q, equations)}</svg>`;
}
