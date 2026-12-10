// Project / document page (full or split; follows the layout). Card: document-typewriter-reveal.
// A floating app window on the ink stage; content blocks are "written" in pairs by a page-coloured mask shrinking right-anchored,
// ONE mint caret riding the reveal front (start at.write on the spoken word); file chips drop in on at.files; the rail
// reveals top->bottom with a growing inner line; then chats drop into the rail one by one on at.chats
// (history-list-stack, 5f apart, light bounce + air shadow), each tagged "follows instructions". Camera = monotone Hermite spline,
// oblique close-up -> full window, no speed jumps.
import React from 'react';
import { Easing, interpolate } from 'remotion';
import { EASE, ramp, mix } from '../fx/Polish';
import { SP, at, cyOf, Chrome, Check, BlurWords, words } from '../common';
import { C, a, INTER, MONO, HEAD } from '../theme';

const PAGE_W = 940, PAGE_H = 720, RAIL_W = 270;
const BG = '#0F1F18';
const CARET = C.mint;

type Cam = { cx: number; cy: number; zoom: number; rotX: number; rotY: number };
const ANCH: (Cam & { frame: number })[] = [
  { frame: 0, cx: 420, cy: 170, zoom: 1.5, rotX: 7, rotY: -16 },
  { frame: 24, cx: 470, cy: 250, zoom: 1.3, rotX: 5, rotY: -11 },
  { frame: 62, cx: 470, cy: 360, zoom: 1.02, rotX: 3, rotY: -5 },
  { frame: 100, cx: 470, cy: 360, zoom: 1.0, rotX: 5, rotY: -3 },
  { frame: 210, cx: 470, cy: 360, zoom: 1.012, rotX: 5, rotY: -3 },
];
const KEYS: (keyof Cam)[] = ['cx', 'cy', 'zoom', 'rotX', 'rotY'];
const hermite = (xs: number[], ys: number[]) => {
  const n = xs.length;
  const d = xs.slice(0, -1).map((x, i) => (ys[i + 1] - ys[i]) / (xs[i + 1] - x));
  const m = xs.map((_, i) => (i === 0 || i === n - 1 ? 0 : d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2));
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const al = m[i] / d[i], be = m[i + 1] / d[i], h = al * al + be * be;
    if (h > 9) { const k = 3 / Math.sqrt(h); m[i] = k * al * d[i]; m[i + 1] = k * be * d[i]; }
  }
  return (x: number) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (i < n - 2 && x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
};
const CURVES = Object.fromEntries(KEYS.map((k) => [k, hermite(ANCH.map((q) => q.frame), ANCH.map((q) => q[k]))])) as Record<keyof Cam, (x: number) => number>;
const camAt = (f: number) => Object.fromEntries(KEYS.map((k) => [k, CURVES[k](f)])) as Cam;

const REVEAL = Easing.bezier(0.4, 0, 0.6, 1);
const WIPE = 9;
const DROP = Easing.bezier(0.2, 1.15, 0.3, 1);

// main-column blocks in page space (x, y, w, h); text drawn as DOM, the mask covers [x, x+w+pad]
type Block = { x: number; y: number; w: number; h: number; cue: number; el: React.ReactNode };

export const ProjectDoc: React.FC<SP> = ({ f, t0, k, p }) => {
  const L = at(t0);
  const fI = L(p.at.write) - 2;
  const fFile = L(p.at.files);
  const fChats = L(p.at.chats);
  const cam = camAt(f);
  const scrY = cyOf(k);
  const X0 = RAIL_W + 40;
  const blocks: Block[] = [
    { x: X0, y: 40, w: Math.min(560, String(p.title).length * 24), h: 56, cue: 4, el: <span style={{ fontFamily: HEAD, fontSize: 46, fontWeight: 700, color: C.white, letterSpacing: '-0.03em' }}>{p.title}</span> },
    { x: X0, y: 112, w: Math.min(560, String(p.section).length * 15), h: 26, cue: 4, el: <span style={{ fontFamily: MONO, fontSize: 20, fontWeight: 700, letterSpacing: '0.14em', color: C.mint }}>{p.section}</span> },
    { x: X0 + 26, y: 176, w: Math.min(560, String(p.lines[0] ?? '').length * 14), h: 34, cue: fI, el: <span style={{ fontFamily: INTER, fontSize: 27, fontWeight: 600, color: C.white }}>{p.lines[0]}</span> },
    { x: X0 + 26, y: 226, w: Math.min(560, String(p.lines[1] ?? '').length * 14), h: 34, cue: fI, el: <span style={{ fontFamily: INTER, fontSize: 27, fontWeight: 600, color: C.white }}>{p.lines[1]}</span> },
    { x: X0 + 26, y: 276, w: Math.min(560, String(p.lines[2] ?? '').length * 14), h: 34, cue: fI + 4.4, el: <span style={{ fontFamily: INTER, fontSize: 27, fontWeight: 600, color: C.white }}>{p.lines[2]}</span> },
    { x: X0, y: 376, w: 120, h: 26, cue: fI + 4.4, el: <span style={{ fontFamily: MONO, fontSize: 20, fontWeight: 700, letterSpacing: '0.14em', color: C.mint }}>FILES</span> },
  ];
  // the single caret: newest block still writing
  let caret = -1;
  blocks.forEach((b, i) => { if (f >= b.cue && f <= b.cue + WIPE + 2) caret = i; });
  const idleBlink = f < 4 ? (Math.floor(f / 4) % 2 === 0 ? 1 : 0.25) : 0;
  const boxIn = ramp(f, fI - 6, 10, EASE.out);
  const files: string[] = (p.files ?? []).slice(0, 3);
  const chats: string[] = (p.chats ?? []).slice(0, 5);
  const railT = interpolate(f, [fI + 14, fI + 24], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.bezier(0.3, 0, 0.2, 1) });
  const railLine = interpolate(f, [fI + 24, fI + 38], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const fTag = L(p.at.tag);

  return (
    <>
      <Chrome right={p.chrome} />
      <div style={{ position: 'absolute', inset: 0, perspective: `${(2200 * cam.zoom).toFixed(1)}px`, perspectiveOrigin: `540px ${scrY.toFixed(1)}px` }}>
        <div style={{
          position: 'absolute', left: 0, top: 0, width: PAGE_W, height: PAGE_H, zoom: cam.zoom,
          transform: `translate(${(540 / cam.zoom - cam.cx).toFixed(3)}px, ${(scrY / cam.zoom - cam.cy).toFixed(3)}px) rotateY(${cam.rotY.toFixed(3)}deg) rotateX(${cam.rotX.toFixed(3)}deg)`,
          transformOrigin: `${cam.cx.toFixed(2)}px ${cam.cy.toFixed(2)}px`, transformStyle: 'preserve-3d',
        }}>
          {/* back light */}
          <div style={{ position: 'absolute', left: -200, top: -160, width: PAGE_W + 400, height: PAGE_H + 320, background: `radial-gradient(ellipse 50% 50% at 50% 50%, ${a('#3DDC97', 0.26)} 0%, ${a('#5FE0D2', 0.08)} 55%, transparent 72%)`, transform: 'translateZ(-40px)' }} />
          <div style={{ position: 'absolute', left: 0, top: 0, width: PAGE_W, height: PAGE_H, borderRadius: 26, overflow: 'hidden', background: BG, boxShadow: `0 0 0 1.5px ${a('#B9F5D8', 0.3)}, 0 70px 160px -20px rgba(0,0,0,0.95), 0 20px 60px rgba(0,0,0,0.55)` }}>
            {/* rail */}
            <div style={{ position: 'absolute', left: 0, top: 0, width: RAIL_W, height: PAGE_H, background: '#0B1813', borderRight: `1.5px solid ${C.line}` }}>
              <div style={{ position: 'absolute', left: 24, top: 40, fontFamily: MONO, fontSize: 18, fontWeight: 700, letterSpacing: '0.14em', color: C.dim }}>CHATS</div>
              <div style={{ position: 'absolute', left: 24, right: 24, top: 78, height: 50, borderRadius: 12, background: a('#3DDC97', 0.14), display: 'flex', alignItems: 'center', padding: '0 14px', fontFamily: INTER, fontSize: 19, fontWeight: 700, color: C.mint }}>+ New chat</div>
              {chats.map((c, i) => {
                const cue = fChats + i * 5;
                if (f < cue) return null;
                const t = interpolate(f, [cue, cue + 9], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: DROP });
                const ap = interpolate(f, [cue, cue + 3], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
                const air = Math.max(0, 1 - t);
                return (
                  <div key={c} style={{ position: 'absolute', left: 14, right: 14, top: 150 + i * 92, height: 80, borderRadius: 14, padding: '12px 14px', boxSizing: 'border-box', background: '#10241B', opacity: ap, transform: `translateY(${(-48 * air).toFixed(1)}px)`, boxShadow: air > 0.02 ? `0 ${12 * air}px ${24 * air}px rgba(0,0,0,${0.45 * air})` : `inset 0 0 0 1px ${C.line}` }}>
                    <div style={{ fontFamily: INTER, fontSize: 20, fontWeight: 700, color: C.white }}>{c}</div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: 6, fontFamily: INTER, fontSize: 15, fontWeight: 700, color: C.mint }}><Check size={18} stroke={3.4} />{p.chatTag}</div>
                  </div>
                );
              })}
              {/* rail reveal patch + inner line */}
              {railT < 1 && <div style={{ position: 'absolute', left: 0, top: 70 + 650 * railT, width: RAIL_W - 2, height: 650 * (1 - railT), background: '#0B1813' }} />}
            </div>
            {f >= fI + 14 && railLine > 0 && <div style={{ position: 'absolute', left: RAIL_W - 2, top: 0, width: 3, height: PAGE_H * railT, background: CARET, opacity: railLine, boxShadow: `0 0 12px ${a('#3DDC97', 0.7)}` }} />}

            {/* instruction box frame */}
            <div style={{ position: 'absolute', left: X0, top: 156, width: PAGE_W - X0 - 36, height: 178, borderRadius: 18, boxShadow: `inset 0 0 0 1.5px ${a('#3DDC97', 0.35 * boxIn)}`, background: a('#3DDC97', 0.05 * boxIn) }} />

            {blocks.map((b, i) => {
              const cover = interpolate(f, [b.cue, b.cue + WIPE], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: REVEAL });
              const bw = b.w + 60;
              const caretX = Math.min(b.x - 4 + bw * (1 - cover), b.x + b.w + 6);
              return (
                <React.Fragment key={i}>
                  <div style={{ position: 'absolute', left: b.x, top: b.y, height: b.h, display: 'flex', alignItems: 'center', whiteSpace: 'nowrap' }}>{b.el}</div>
                  {cover > 0 && (
                    <div style={{ position: 'absolute', left: b.x - 4, top: b.y - 3, width: bw, height: b.h + 6, overflow: 'hidden' }}>
                      <div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: `${cover * 100}%`, background: i >= 2 && i <= 4 ? '#11281E' : BG }} />
                    </div>
                  )}
                  {i === caret && (
                    <div style={{ position: 'absolute', left: caretX, top: b.y + 3, width: 3, height: b.h - 6, background: CARET, borderRadius: 2, boxShadow: `0 0 8px ${a('#3DDC97', 0.7)}, 0 0 20px ${a('#3DDC97', 0.4)}`, opacity: cover > 0 ? 1 : interpolate(f, [b.cue + WIPE, b.cue + WIPE + 2], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }} />
                  )}
                </React.Fragment>
              );
            })}
            {idleBlink > 0 && <div style={{ position: 'absolute', left: X0 - 4, top: 46, width: 3, height: 44, background: CARET, opacity: idleBlink }} />}

            {/* file chips drop */}
            {files.map((fl, i) => {
              const cue = fFile + i * 5;
              if (f < cue) return null;
              const t = interpolate(f, [cue, cue + 9], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: DROP });
              const ap = interpolate(f, [cue, cue + 3], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
              const air = Math.max(0, 1 - t);
              return (
                <div key={fl} style={{ position: 'absolute', left: X0 + i * 200, top: 420, width: 186, height: 112, borderRadius: 16, background: '#132A21', padding: 14, boxSizing: 'border-box', opacity: ap, transform: `translateY(${(-48 * air).toFixed(1)}px)`, boxShadow: air > 0.02 ? `0 ${14 * air}px ${26 * air}px rgba(0,0,0,${0.5 * air})` : `inset 0 0 0 1px ${C.line}` }}>
                  <div style={{ width: 38, height: 46, borderRadius: 6, background: a('#FF5A5A', 0.85), display: 'flex', alignItems: 'flex-end', justifyContent: 'center', paddingBottom: 4, boxSizing: 'border-box', fontFamily: MONO, fontSize: 11, fontWeight: 800, color: '#fff' }}>PDF</div>
                  <div style={{ marginTop: 10, fontFamily: INTER, fontSize: 17, fontWeight: 700, color: C.white, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{fl}</div>
                </div>
              );
            })}

            {/* the payoff line */}
            <div style={{ position: 'absolute', left: X0, right: 36, top: 580, height: 96, borderRadius: 18, background: a('#3DDC97', 0.12 * ramp(f, fTag, 10, EASE.out)), boxShadow: `inset 0 0 0 1.5px ${a('#3DDC97', 0.45 * ramp(f, fTag, 10, EASE.out))}`, display: 'flex', alignItems: 'center', padding: '0 24px', boxSizing: 'border-box' }}>
              <BlurWords f={f} dy={20} blur={8} gap="0.26em" style={{ fontFamily: INTER, fontSize: 28, fontWeight: 800, color: C.white, letterSpacing: '-0.015em' }}
                words={words(p.tag, fTag, 2.4, 18, (w) => ((p.tagAccent ?? []).includes(w) ? { color: C.mint } : undefined))} />
            </div>
            <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 3, background: `linear-gradient(90deg, transparent, ${a('#B9F5D8', 0.7)}, transparent)` }} />
          </div>
        </div>
      </div>
    </>
  );
};
