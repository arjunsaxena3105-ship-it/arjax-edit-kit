// Pill captions (series style): sentence case, 2-4 word phrases, dark pill, highlight words turn mint as they are spoken.
// The pill rides the seam between the MG panel and the face (y = capY(k)); over full-screen MG it sits in the lower third.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { EASE, ramp } from './fx/Polish';
import { C, D, INTER, a } from './theme';

export const Captions: React.FC<{ y: number }> = ({ y }) => {
  const g = useCurrentFrame();
  const t = g / 30;
  const ph = D.caps.find((c) => t >= c.t0 && t < c.t1);
  if (!ph) return null;
  const fIn = (t - ph.t0) * 30;
  const p = ramp(fIn, 0, 5, EASE.snappy);
  const prev = D.caps.find((c) => Math.abs(c.t1 - ph.t0) < 0.04);
  const chained = !!prev; // back-to-back phrases swap without a fade (no flicker)
  const op = chained ? 1 : p;
  const sc = chained ? 0.96 + 0.04 * p : 0.9 + 0.1 * p;
  const outF = (ph.t1 - t) * 30;
  const next = D.caps.find((c) => Math.abs(c.t0 - ph.t1) < 0.04);
  const outO = next ? 1 : Math.min(1, outF / 4);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: y, height: 0, display: 'flex', justifyContent: 'center', alignItems: 'flex-start', pointerEvents: 'none' }}>
      <div style={{
        transform: `translateY(-50%) scale(${sc.toFixed(4)})`, opacity: op * outO,
        padding: '14px 30px 16px', borderRadius: 24, maxWidth: 960,
        background: 'rgba(7,13,10,0.86)', boxShadow: `inset 0 0 0 1.5px ${a('#3DDC97', 0.22)}, 0 14px 34px -12px rgba(0,0,0,0.7)`,
        fontFamily: INTER, fontSize: 56, fontWeight: 800, letterSpacing: '-0.02em', lineHeight: 1.1, color: C.white, whiteSpace: 'nowrap',
        display: 'flex', gap: '0.26em',
      }}>
        {ph.words.map((w, i) => {
          const said = t >= w.t - 0.02;
          const k = ramp((t - w.t) * 30, 0, 4, EASE.out);
          return (
            <span key={i} style={{
              color: w.hi && said ? C.mint : C.white,
              opacity: said ? 1 : 0.55,
              transform: w.hi && said ? `scale(${(1 + 0.08 * (1 - k)).toFixed(3)})` : undefined,
              display: 'inline-block',
              textShadow: w.hi && said ? `0 0 18px ${a('#3DDC97', 0.35)}` : undefined,
            }}>{w.w}</span>
          );
        })}
      </div>
    </div>
  );
};
