// Money notes flying away over the punchline (edl.json "notes": start, label, symbol), e.g. on "paise barbaad". They rise from the bottom corners and fan OUT (never across the face), flutter, and leave the frame.
// Colour stays on the notes while the face is B&W. Deterministic seeds.
import React from 'react';
import { useCurrentFrame } from 'remotion';
import { EASE, ramp } from '../fx/Polish';
import { mulberry32 } from '../common';
import { E, HEAD, INTER } from '../theme';

const N = 16;
const NOTES = Array.from({ length: N }, (_, i) => {
  const r = mulberry32(i * 97 + 5);
  const side = i % 2 === 0 ? -1 : 1;
  return {
    side,
    x0: side < 0 ? 40 + r() * 260 : 780 + r() * 260,
    delay: (i < 4 ? 0 : 7) + Math.floor(i / 2) * 1.6 + r() * 2,
    vx: side * (5 + r() * 9),
    vy: -(26 + r() * 16),
    spin: side * (3 + r() * 6),
    rot0: side * (10 + r() * 30),
    flut: 0.18 + r() * 0.2,
    s: 0.75 + r() * 0.45,
  };
});

const Note: React.FC<{ label: string; symbol: string }> = ({ label, symbol }) => (
  <div style={{ width: 230, height: 112, borderRadius: 10, background: 'linear-gradient(135deg, #8FE3B6 0%, #4FB985 55%, #2F8F62 100%)', boxShadow: 'inset 0 0 0 4px rgba(255,255,255,0.35), inset 0 0 0 9px rgba(20,80,50,0.35), 0 16px 30px -10px rgba(0,0,0,0.6)', position: 'relative', overflow: 'hidden' }}>
    <div style={{ position: 'absolute', left: 82, top: 16, width: 80, height: 80, borderRadius: 40, background: 'rgba(255,255,255,0.28)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: INTER, fontSize: 50, fontWeight: 900, color: '#0D3B26' }}>{symbol}</div>
    <div style={{ position: 'absolute', left: 16, top: 10, fontFamily: HEAD, fontSize: 26, fontWeight: 700, color: '#0D3B26' }}>{label}</div>
    <div style={{ position: 'absolute', right: 16, bottom: 8, fontFamily: HEAD, fontSize: 26, fontWeight: 700, color: '#0D3B26' }}>{label}</div>
  </div>
);

export const Notes: React.FC = () => {
  const g = useCurrentFrame();
  const start = E.notes.start * 30 - 2;
  if (g < start) return null;
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', overflow: 'hidden' }}>
      {NOTES.map((n, i) => {
        const t = g - start - n.delay;
        if (t < 0) return null;
        const y = 1960 + n.vy * t + 0.18 * t * t * 0; // steady climb
        const x = n.x0 + n.vx * t + Math.sin(t * n.flut) * 40;
        const rot = n.rot0 + n.spin * t;
        const flip = Math.cos(t * n.flut * 1.6); // paper flip (scaleY)
        const o = ramp(t, 0, 4, EASE.out);
        if (y < -260) return null;
        return (
          <div key={i} style={{ position: 'absolute', left: x - 115, top: y - 56, opacity: o, transform: `rotate(${rot.toFixed(2)}deg) scale(${n.s.toFixed(3)}, ${(n.s * (0.35 + 0.65 * Math.abs(flip))).toFixed(3)})`, filter: t < 6 ? `blur(${((6 - t) * 0.8).toFixed(2)}px)` : undefined }}>
            <Note label={E.notes.label ?? ''} symbol={E.notes.symbol ?? '₹'} />
          </div>
        );
      })}
    </div>
  );
};
