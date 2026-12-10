import React from 'react';
import { useCurrentFrame } from 'remotion';
import { EASE, ramp, Grain, Vignette } from './fx/Polish';
import { C, a, HEAD, INTER, MONO, E } from './theme';

// Props every scene gets: local frame f, global start t0 (s), layout fullness k (0 split .. 1 full), panel height H.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type SP = { f: number; t0: number; k: number; H: number; p: any };
// global seconds -> scene-local frame
export const at = (t0: number) => (t: number) => (t - t0) * 30;
// content block centre in the panel: 480 in split, 800 in full (keeps the lower-third caption band free)
export const cyOf = (k: number) => 480 + 320 * k;

// ── blur-slide (card typography/blur-slide): y + blur + opacity share ONE progress p, one ease-out curve ──
export type BWord = { text: string; start: number; dur?: number; style?: React.CSSProperties; track?: [number, number] };
export const BlurWords: React.FC<{ words: BWord[]; dy: number; blur: number; gap?: string; style?: React.CSSProperties; f?: number }> = ({
  words, dy, blur, gap = '0.24em', style, f,
}) => {
  const cf = useCurrentFrame();
  const frame = f ?? cf;
  return (
    <div style={{ display: 'flex', alignItems: 'baseline', gap, whiteSpace: 'nowrap', ...style }}>
      {words.map((w, i) => {
        const p = ramp(frame, w.start, w.dur ?? 22, EASE.out);
        return (
          <span key={i} style={{
            display: 'inline-block', opacity: p,
            transform: `translateY(${((1 - p) * dy).toFixed(2)}px)`,
            filter: p >= 0.999 ? undefined : `blur(${((1 - p) * blur).toFixed(2)}px)`,
            letterSpacing: w.track ? `${(w.track[0] + (w.track[1] - w.track[0]) * p).toFixed(4)}em` : undefined,
            ...w.style,
          }}>{w.text}</span>
        );
      })}
    </div>
  );
};
// split a sentence into blur-slide words with a fixed stagger
export const words = (s: string, start: number, gap: number, dur = 20, style?: (w: string, i: number) => React.CSSProperties | undefined): BWord[] =>
  s.split(' ').map((text, i) => ({ text, start: start + i * gap, dur, style: style?.(text, i) }));

// the whole-element version of the same three-channel reveal
export const blurIn = (f: number, start: number, dur = 18, dy = 26, blur = 10): React.CSSProperties => {
  const p = ramp(f, start, dur, EASE.out);
  return { opacity: p, transform: `translateY(${((1 - p) * dy).toFixed(2)}px)`, filter: p >= 0.999 ? undefined : `blur(${((1 - p) * blur).toFixed(2)}px)` };
};

// ── panel stage: ink field + a mint key light + grain/vignette (shared under every dark scene) ──
export const PanelBg: React.FC<{ H: number }> = ({ H }) => {
  const f = useCurrentFrame();
  const b = 1 + 0.08 * Math.sin(f / 40);
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: H, overflow: 'hidden', background: `linear-gradient(180deg, ${C.ink} 0%, ${C.ink2} 60%, #0B1C15 100%)` }}>
      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse 70% 42% at 28% 0%, ${a('#3DDC97', 0.16 * b)} 0%, ${a('#3DDC97', 0)} 70%), radial-gradient(ellipse 60% 40% at 92% 100%, ${a('#5FE0D2', 0.08)} 0%, ${a('#5FE0D2', 0)} 70%)` }} />
      {/* faint dot grid, texture only */}
      <div style={{ position: 'absolute', inset: 0, opacity: 0.5, backgroundImage: `radial-gradient(${a('#B9F5D8', 0.07)} 1.2px, transparent 1.4px)`, backgroundSize: '36px 36px' }} />
      <Vignette strength={0.45} inner={0.45} color="#020805" />
      <Grain opacity={0.08} blend="soft-light" />
    </div>
  );
};

// series chrome at the top of the panel (Reel 11 had the same corner labels)
export const Chrome: React.FC<{ right?: string }> = ({ right = '' }) => (
  <div style={{ position: 'absolute', left: 56, right: 56, top: 44, display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 22, fontWeight: 700, letterSpacing: '0.12em', color: a('#B9F5D8', 0.7) }}>
    <span><span style={{ color: C.mint }}>●</span>&nbsp; {E.series}</span>
    <span style={{ color: C.dim }}>{right}</span>
  </div>
);

export const Check: React.FC<{ size?: number; color?: string; stroke?: number }> = ({ size = 40, color = C.mint, stroke = 3 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none"><path d="M5 12.5l4.3 4.3L19 7.5" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" /></svg>
);
export const Cross: React.FC<{ size?: number; color?: string; stroke?: number }> = ({ size = 40, color = C.red, stroke = 3 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none"><path d="M6.5 6.5l11 11M17.5 6.5l-11 11" stroke={color} strokeWidth={stroke} strokeLinecap="round" /></svg>
);

// small glass card surface for UI mock-ups on the ink field
export const card = (r = 28): React.CSSProperties => ({
  borderRadius: r,
  background: `linear-gradient(180deg, ${C.surface2} 0%, ${C.surface} 100%)`,
  boxShadow: `inset 0 1px 0 ${a('#B9F5D8', 0.16)}, 0 0 0 1.5px ${a('#B9F5D8', 0.1)}, 0 40px 90px -30px rgba(0,0,0,0.85), 0 12px 30px -12px rgba(0,0,0,0.6)`,
});

export const label: React.CSSProperties = { fontFamily: MONO, fontSize: 24, fontWeight: 700, letterSpacing: '0.14em', color: C.mint };
export const H_STYLE = (size: number, weight = 700): React.CSSProperties => ({ fontFamily: HEAD, fontSize: size, fontWeight: weight, letterSpacing: '-0.035em', lineHeight: 1, color: C.white });
export const BODY = (size: number, weight = 600): React.CSSProperties => ({ fontFamily: INTER, fontSize: size, fontWeight: weight, letterSpacing: '-0.015em', color: C.white });

// deterministic PRNG (mulberry32), seed from index
export const mulberry32 = (s: number) => () => {
  let t = (s += 0x6d2b79f5);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
