/* infographic-long — Remotion data-chart clips (lineless editorial style; 1-2 px strokes allowed on axes only).
 * Every composition takes JSON props (see DEFAULTS) and a "mode":
 *   card -> 1260x709 white card content (mounted inside the HyperFrames .il-card over a dimmed scene)
 *   full -> 1920x1080 on a textured solid ("bg"), for abstract data scenes
 * Charts grow from 0 over `grow` seconds starting at `delay` (start the HyperFrames clip ~0.2 s before the card pops so
 * bars are moving on entry); numbers land with the bars. Total length = `seconds`.
 * Compositions: Bars (vertical, highlight one), HBars (ranking), Line (trend + end marker), Donut (share), Compare (two big
 * stacks, A vs B), Stat (big number + caption + sparkline).
 */
import React from "react";
import { AbsoluteFill, Composition, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";

const font = new FontFace("Montserrat", `url(${staticFile("montserrat-var.woff2")})`, { weight: "100 900" });
if (typeof document !== "undefined") { font.load().then((f) => document.fonts.add(f)); }

const C = { ink: "#21243c", sub: "#6b7385", grid: "#e2e8ee", blue: "#4689b3", sky: "#29a5dc", red: "#e52521", gold: "#f5a623", green: "#3fae5a", card: "#ffffff" };
type Base = { mode?: "card" | "full"; bg?: string; title?: string; eyebrow?: string; unit?: string; source?: string; seconds?: number; delay?: number; grow?: number; decimals?: number };

const useGrow = (p: Base) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return interpolate(f, [(p.delay ?? 0.15) * fps, ((p.delay ?? 0.15) + (p.grow ?? 1.1)) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
};
const fmt = (v: number, d = 0) => v.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });

const Frame: React.FC<{ p: Base; children: React.ReactNode }> = ({ p, children }) => {
  const full = p.mode === "full"; const dark = full;
  return (
    <AbsoluteFill style={{ background: full ? (p.bg || "#2b2a9b") : C.card, fontFamily: "Montserrat, Arial, sans-serif", color: dark ? "#fff" : C.ink, padding: full ? "90px 140px" : "46px 60px" }}>
      {full && <Texture color={p.bg || "#2b2a9b"} />}
      <div style={{ position: "relative", display: "flex", alignItems: "center", gap: 16, marginBottom: full ? 30 : 18 }}>
        {p.eyebrow && <span style={{ background: C.red, color: "#fff", fontWeight: 800, fontSize: full ? 26 : 20, padding: "6px 16px", borderRadius: 999, textTransform: "uppercase", letterSpacing: 0.5 }}>{p.eyebrow}</span>}
        {p.title && <span style={{ fontWeight: 800, fontSize: full ? 52 : 38, letterSpacing: -0.5 }}>{p.title}</span>}
      </div>
      <div style={{ position: "relative", flex: 1, display: "flex" }}>{children}</div>
      {p.source && <div style={{ position: "relative", marginTop: 10, fontSize: full ? 20 : 16, fontWeight: 600, color: dark ? "rgba(255,255,255,.7)" : C.sub }}>Source: {p.source}</div>}
    </AbsoluteFill>
  );
};
const Texture: React.FC<{ color: string }> = ({ color }) => {
  const rows = Array.from({ length: 22 }, (_, i) => i);
  return <AbsoluteFill>{rows.map((i) => <div key={i} style={{ position: "absolute", left: ((i * 397) % 1700) - 120, top: (i * 131) % 1080, width: 200 + ((i * 211) % 480), height: 34, borderRadius: 20, background: "rgba(0,0,0,.07)" }} />)}</AbsoluteFill>;
};

type BarsP = Base & { labels: string[]; values: number[]; highlight?: number; colors?: string[] };
const Bars: React.FC<BarsP> = (p) => {
  const g = useGrow(p); const max = Math.max(...p.values) * 1.12; const full = p.mode === "full";
  return (
    <Frame p={p}>
      <div style={{ flex: 1, display: "flex", alignItems: "flex-end", gap: full ? 40 : 28, borderBottom: `2px solid ${full ? "rgba(255,255,255,.5)" : C.grid}`, paddingBottom: 4 }}>
        {p.values.map((v, i) => {
          const hi = p.highlight === i; const col = p.colors?.[i] || (hi ? C.red : full ? "#ffffff" : C.blue);
          const k = Math.min(1, Math.max(0, g * 1.25 - i * 0.06));
          return (
            <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end", height: "100%" }}>
              <div style={{ fontWeight: 900, fontSize: full ? 44 : 32, marginBottom: 8, opacity: k > 0.05 ? 1 : 0 }}>{fmt(v * k, p.decimals)}{p.unit}</div>
              <div style={{ width: "100%", height: `${(v / max) * 78 * k}%`, background: col, borderRadius: "10px 10px 0 0" }} />
              <div style={{ marginTop: 10, fontWeight: 700, fontSize: full ? 26 : 20, color: full ? "rgba(255,255,255,.9)" : C.sub, textAlign: "center" }}>{p.labels[i]}</div>
            </div>
          );
        })}
      </div>
    </Frame>
  );
};

type HBarsP = Base & { labels: string[]; values: number[]; highlight?: number };
const HBars: React.FC<HBarsP> = (p) => {
  const g = useGrow(p); const max = Math.max(...p.values) * 1.05; const full = p.mode === "full";
  return (
    <Frame p={p}>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", justifyContent: "center", gap: full ? 22 : 16 }}>
        {p.values.map((v, i) => { const k = Math.min(1, Math.max(0, g * 1.3 - i * 0.07)); const hi = p.highlight === i;
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div style={{ width: full ? 300 : 230, textAlign: "right", fontWeight: 700, fontSize: full ? 28 : 22 }}>{p.labels[i]}</div>
              <div style={{ flex: 1, height: full ? 52 : 40, position: "relative" }}>
                <div style={{ width: `${(v / max) * 86 * k}%`, height: "100%", borderRadius: 10, background: hi ? C.red : full ? "#fff" : C.blue }} />
              </div>
              <div style={{ width: 170, fontWeight: 900, fontSize: full ? 34 : 26 }}>{fmt(v * k, p.decimals)}{p.unit}</div>
            </div>); })}
      </div>
    </Frame>
  );
};

type LineP = Base & { labels: string[]; values: number[]; markLast?: boolean; color?: string; yMin?: number; yMax?: number };
const Line: React.FC<LineP> = (p) => {
  const g = useGrow({ ...p, grow: p.grow ?? 1.8 }); const full = p.mode === "full";
  const W = full ? 1640 : 1140, H = full ? 700 : 470;
  const lo = p.yMin ?? Math.min(...p.values) * 0.9, hi = p.yMax ?? Math.max(...p.values) * 1.1;
  const pts = p.values.map((v, i) => [40 + (i / (p.values.length - 1)) * (W - 120), H - 40 - ((v - lo) / (hi - lo)) * (H - 90)]);
  const n = (pts.length - 1) * g; const k = Math.floor(n); const fr = n - k;
  const vis = pts.slice(0, k + 1); if (k < pts.length - 1) vis.push([pts[k][0] + (pts[k + 1][0] - pts[k][0]) * fr, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * fr]);
  const d = vis.map((q, i) => `${i ? "L" : "M"}${q[0]},${q[1]}`).join(" "); const last = vis[vis.length - 1];
  const col = p.color || C.red; const curV = p.values[Math.min(p.values.length - 1, Math.round(n))];
  return (
    <Frame p={p}>
      <svg width={W} height={H} style={{ overflow: "visible" }}>
        {[0, 1, 2, 3].map((i) => <line key={i} x1={40} x2={W - 60} y1={50 + i * ((H - 90) / 3)} y2={50 + i * ((H - 90) / 3)} stroke={full ? "rgba(255,255,255,.25)" : C.grid} strokeWidth={2} />)}
        <path d={`${d} L${last[0]},${H - 40} L40,${H - 40} Z`} fill={col} opacity={0.12} />
        <path d={d} fill="none" stroke={col} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" />
        {p.markLast !== false && <circle cx={last[0]} cy={last[1]} r={16} fill={col} />}
        {p.markLast !== false && <text x={last[0]} y={last[1] - 32} textAnchor="middle" fontWeight={900} fontSize={full ? 46 : 36} fill={full ? "#fff" : C.ink}>{fmt(curV, p.decimals)}{p.unit}</text>}
        {p.labels.map((l, i) => (i % Math.ceil(p.labels.length / 8) === 0 || i === p.labels.length - 1) ? <text key={i} x={pts[i][0]} y={H} textAnchor="middle" fontWeight={700} fontSize={full ? 24 : 18} fill={full ? "rgba(255,255,255,.85)" : C.sub}>{l}</text> : null)}
      </svg>
    </Frame>
  );
};

type DonutP = Base & { value: number; label?: string; color?: string };
const Donut: React.FC<DonutP> = (p) => {
  const g = useGrow(p); const full = p.mode === "full"; const R = full ? 250 : 190, sw = full ? 70 : 54;
  const circ = 2 * Math.PI * R; const v = p.value * g;
  return (
    <Frame p={p}>
      <div style={{ flex: 1, display: "flex", alignItems: "center", justifyContent: "center", gap: 70 }}>
        <svg width={R * 2 + sw} height={R * 2 + sw}>
          <circle cx={R + sw / 2} cy={R + sw / 2} r={R} fill="none" stroke={full ? "rgba(255,255,255,.9)" : C.grid} strokeWidth={sw} />
          <circle cx={R + sw / 2} cy={R + sw / 2} r={R} fill="none" stroke={p.color || C.gold} strokeWidth={sw} strokeDasharray={`${(circ * v) / 100} ${circ}`} transform={`rotate(-90 ${R + sw / 2} ${R + sw / 2})`} />
          <text x={R + sw / 2} y={R + sw / 2 + (full ? 30 : 22)} textAnchor="middle" fontWeight={900} fontSize={full ? 96 : 72} fill={p.color || C.gold}>{fmt(v, p.decimals)}%</text>
        </svg>
        {p.label && <div style={{ fontWeight: 800, fontSize: full ? 48 : 36, maxWidth: 520, lineHeight: 1.15 }}>{p.label}</div>}
      </div>
    </Frame>
  );
};

type CompareP = Base & { a: { label: string; value: number; color?: string }; b: { label: string; value: number; color?: string } };
const Compare: React.FC<CompareP> = (p) => {
  const g = useGrow(p); const full = p.mode === "full"; const max = Math.max(p.a.value, p.b.value);
  const col = (x: CompareP["a"], i: number) => (
    <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "flex-end" }}>
      <div style={{ fontWeight: 900, fontSize: full ? 72 : 54 }}>{fmt(x.value * g, p.decimals)}{p.unit}</div>
      <div style={{ width: "62%", height: `${(x.value / max) * 70 * g}%`, background: x.color || (i ? C.red : C.blue), borderRadius: "14px 14px 0 0", marginTop: 10 }} />
      <div style={{ fontWeight: 800, fontSize: full ? 34 : 26, marginTop: 14 }}>{x.label}</div>
    </div>);
  return <Frame p={p}><div style={{ flex: 1, display: "flex", gap: 60 }}>{col(p.a, 0)}<div style={{ alignSelf: "center", fontWeight: 900, fontSize: full ? 60 : 44, color: C.red }}>VS</div>{col(p.b, 1)}</div></Frame>;
};

type StatP = Base & { value: number; prefix?: string; caption?: string; spark?: number[]; color?: string };
const Stat: React.FC<StatP> = (p) => {
  const g = useGrow(p); const f = useCurrentFrame(); const { fps } = useVideoConfig(); const full = p.mode === "full";
  const pop = spring({ frame: f - (p.delay ?? 0.15) * fps, fps, config: { damping: 12 } });
  const sp = p.spark || []; const lo = Math.min(...sp), hi = Math.max(...sp);
  return (
    <Frame p={p}>
      <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontWeight: 900, fontSize: full ? 220 : 160, letterSpacing: -4, color: p.color || (full ? "#fff" : C.ink), transform: `scale(${0.6 + 0.4 * pop})` }}>{p.prefix}{fmt(p.value * g, p.decimals)}{p.unit}</div>
        {p.caption && <div style={{ fontWeight: 700, fontSize: full ? 40 : 30, opacity: g }}>{p.caption}</div>}
        {sp.length > 1 && <svg width={700} height={120} style={{ marginTop: 30 }}><polyline fill="none" stroke={C.red} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" points={sp.slice(0, Math.max(2, Math.ceil(sp.length * g))).map((v, i) => `${(i / (sp.length - 1)) * 700},${110 - ((v - lo) / (hi - lo || 1)) * 100}`).join(" ")} /></svg>}
      </div>
    </Frame>
  );
};

const DEFAULTS: Record<string, any> = {
  Bars: { mode: "card", eyebrow: "Debt", title: "US debt-to-GDP", unit: "%", labels: ["2000", "2008", "2012", "2020", "2024"], values: [55, 64, 100, 126, 122], highlight: 4, seconds: 6 },
  HBars: { mode: "card", eyebrow: "Holders", title: "Who owns US debt", unit: "T", decimals: 1, labels: ["Japan", "China", "UK", "Luxembourg"], values: [1.1, 0.8, 0.7, 0.4], highlight: 1, seconds: 6 },
  Line: { mode: "card", eyebrow: "Rates", title: "10-year yield", unit: "%", decimals: 1, labels: ["2020", "2021", "2022", "2023", "2024", "2025"], values: [0.9, 1.5, 3.9, 4.9, 4.6, 5.2], seconds: 6 },
  Donut: { mode: "full", bg: "#2e5d5a", eyebrow: "Bonds", value: 48, label: "of a typical pension is in bonds", seconds: 5 },
  Compare: { mode: "card", eyebrow: "Cloud", title: "Who runs Europe's cloud", unit: "%", a: { label: "US giants", value: 70 }, b: { label: "European", value: 15 }, seconds: 6 },
  Stat: { mode: "full", bg: "#2b2a9b", value: 830, unit: "B", caption: "riding on the basis trade", seconds: 5 },   // CLI props merge over these: keep optional keys (prefix, spark) out
};
const COMPS: Record<string, React.FC<any>> = { Bars, HBars, Line, Donut, Compare, Stat };

export const Root: React.FC = () => (
  <>
    {Object.entries(COMPS).map(([id, Comp]) => (
      <Composition key={id} id={id} component={Comp} fps={30} width={1920} height={1080} durationInFrames={150} defaultProps={DEFAULTS[id]}
        calculateMetadata={({ props }: any) => ({ durationInFrames: Math.round((props.seconds ?? 5) * 30), width: props.mode === "full" ? 1920 : 1260, height: props.mode === "full" ? 1080 : 709 })} />
    ))}
  </>
);
