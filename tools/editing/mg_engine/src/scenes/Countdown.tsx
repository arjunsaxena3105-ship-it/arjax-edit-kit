// Dial (full, paper). Card: countdown-arc-scatter, portrait re-layout. Equal numbers on a big arc sweep down the range
// (anticipation +3° then spring, damping 12 / stiffness 60) and the hero (nums[6]) settles at the top at at.hero, flies into the
// title's first slot, the rest de-focus in place; the title words blur in and the last one turns the accent colour.
import React from 'react';
import { EASE, SpeedBlur, Grain, ramp, mix } from '../fx/Polish';
import { springAt } from '../fx/Look';
import { SP } from '../common';
import { C, a, INTER, MONO } from '../theme';

// nums: uneven steps read as a real range; the hero must be nums[6] (it lands at angle 0)
const HERO = 6;
const SP_DEG = 17;
const SWEEP = HERO * SP_DEG; // 102°: starts with 50 at the top
const R = 640;
const CX = 540;
const CY = 1330; // arc top y = 690
const NUM_SIZE = 104;
const TITLE_SIZE = 116;
const ARC = 730;
const SLOT_EM = 0.6;
const TITLE_Y = 930;
const GAP_EM = 0.24;

const rotAt = (cf: number) => {
  const pre = SWEEP + 3 * ramp(cf, 0, 5, EASE.swift);
  if (cf <= 5) return pre;
  return (SWEEP + 3) * (1 - springAt(cf, 5, { damping: 12, stiffness: 60 }));
};
const handAt = (cf: number) => ramp(cf, 32, 20, EASE.swift);
const outAt = (cf: number) => ramp(cf, 28, 16, EASE.swift);
const deg = Math.PI / 180;
const polar = (ang: number, r: number) => ({ x: CX + Math.sin(ang * deg) * r, y: CY - Math.cos(ang * deg) * r });
const windowOp = (pa: number) => Math.min(1, Math.max(0, (50 - Math.abs(pa)) / 16));

const numState = (i: number, cf: number, SLOT_CX: number) => {
  const pa = (i - HERO) * SP_DEG + rotAt(cf);
  let { x, y } = polar(pa, R);
  let rSelf = pa, op = windowOp(pa), size = NUM_SIZE;
  if (i === HERO) {
    const h = handAt(cf);
    x = mix(x, SLOT_CX, h); y = mix(y, TITLE_Y, h); rSelf *= 1 - h; size = mix(NUM_SIZE, TITLE_SIZE, h); op = Math.max(op, h);
  } else op *= 1 - outAt(cf);
  return { x, y, rSelf, op, size };
};
const TICKS = Array.from({ length: 64 }, (_, k) => (k - 40) * 3.4 + 0);

export const Countdown: React.FC<SP> = ({ f, t0, p }) => {
  // card frame 0 sits so the spring settles (~card frame 31-34) on at.hero
  const OFF = Math.round((p.at.hero - t0) * 30) - 31;
  const cf = f - OFF;
  const words = (p.title as string[]).map((text, k, all) => ({ text, win: [42 + k * 5, 56 + k * 5 + (k === all.length - 1 ? 3 : 0)] as [number, number] }));
  const TITLE_EM = SLOT_EM + GAP_EM * words.length + (p.titleEm as number);
  const TITLE_X0 = CX - (TITLE_EM * TITLE_SIZE) / 2;
  const SLOT_CX = TITLE_X0 + (SLOT_EM * TITLE_SIZE) / 2;
  const rot = rotAt(cf);
  const out = outAt(cf);
  const push = 1 + 0.008 * ramp(cf, 0, 110, EASE.smooth);
  const frameIn = ramp(f, 0, 14, EASE.out);
  const tint = ramp(cf, 64, 12, EASE.swift);
  const cmd = ramp(cf, 62, 16, EASE.snappy);
  const ink = C.paperInk, acc = C.paperAccent;
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'hidden', background: `radial-gradient(ellipse 70% 45% at 50% 38%, #FBFDFA 0%, ${C.paper} 60%, #E3EBE4 100%)` }}>
      {/* grid frame: hairline + labels */}
      <div style={{ position: 'absolute', left: 70, right: 70, top: 300, height: 1.5, background: a(ink, 0.45), transform: `scaleX(${frameIn})`, transformOrigin: 'left' }} />
      <div style={{ position: 'absolute', top: 252, left: 70, fontFamily: INTER, fontSize: 26, fontWeight: 800, letterSpacing: '0.14em', color: ink, opacity: frameIn }}>{p.label}</div>
      <div style={{ position: 'absolute', top: 252, right: 70, fontFamily: MONO, fontSize: 24, fontWeight: 700, letterSpacing: '0.1em', color: a(ink, 0.55), opacity: frameIn }}>{p.labelRight}</div>

      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push})`, transformOrigin: '50% 45%' }}>
        <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, opacity: 1 - out }}>
          {TICKS.map((ang, k) => {
            const pa = ang + rot;
            const op = windowOp(pa);
            if (op <= 0) return null;
            const major = Math.abs(((ang % SP_DEG) + SP_DEG) % SP_DEG) < 0.01 || k % 5 === 0;
            const p0 = polar(pa, major ? 530 : 545), p1 = polar(pa, 566);
            return <line key={k} x1={p0.x} y1={p0.y} x2={p1.x} y2={p1.y} stroke={ink} strokeOpacity={op * (major ? 0.7 : 0.28)} strokeWidth={major ? 3 : 1.5} strokeLinecap="round" />;
          })}
          {(() => { const ang = rot * 0.35; const p0 = polar(ang, 446), p1 = polar(ang, 516); return <line x1={p0.x} y1={p0.y} x2={p1.x} y2={p1.y} stroke={acc} strokeWidth={6} strokeLinecap="round" />; })()}
        </svg>
        <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, opacity: (1 - out * 0.65) * frameIn }}>
          <path d={`M ${polar(-50, ARC).x} ${polar(-50, ARC).y} A ${ARC} ${ARC} 0 0 1 ${polar(50, ARC).x} ${polar(50, ARC).y}`} fill="none" stroke={a(ink, 0.3)} strokeWidth={1.5} />
          <path d={`M ${CX - 13} ${CY - ARC + 8} L ${CX + 13} ${CY - ARC + 8} L ${CX} ${CY - ARC + 30} Z`} fill={acc} />
        </svg>

        {(p.nums as number[]).map((n, i) => {
          const s = numState(i, cf, SLOT_CX);
          if (s.op <= 0.002) return null;
          const p0 = numState(i, cf - 0.5, SLOT_CX), p1 = numState(i, cf + 0.5, SLOT_CX);
          const blurOut = i === HERO ? 0 : out * 6;
          const B = 340;
          return (
            <div key={i} style={{ position: 'absolute', left: s.x - B / 2, top: s.y - B / 2, width: B, height: B }}>
              <SpeedBlur vx={p1.x - p0.x} vy={p1.y - p0.y} amount={0.16} max={14}>
                <div style={{
                  position: 'absolute', left: B / 2, top: B / 2, width: `${SLOT_EM}em`, textAlign: 'center', fontFamily: INTER, fontWeight: 800, fontSize: s.size, lineHeight: 1,
                  letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', color: ink, opacity: s.op, whiteSpace: 'nowrap',
                  transform: `translate(-50%,-50%) rotate(${s.rSelf.toFixed(3)}deg)`, filter: blurOut > 0.05 ? `blur(${blurOut.toFixed(2)}px)` : undefined,
                }}>{n}</div>
              </SpeedBlur>
            </div>
          );
        })}

        <div style={{ position: 'absolute', left: TITLE_X0, top: TITLE_Y, transform: 'translateY(-50%)', display: 'flex', alignItems: 'center', fontFamily: INTER, fontWeight: 800, fontSize: TITLE_SIZE, lineHeight: 1, letterSpacing: '-0.03em', color: ink, whiteSpace: 'nowrap' }}>
          <span style={{ display: 'inline-block', width: `${SLOT_EM}em` }} />
          {words.map((w, k) => {
            const q = ramp(cf, w.win[0], w.win[1] - w.win[0], EASE.out);
            const last = k === words.length - 1;
            return (
              <span key={k} style={{ display: 'inline-block', marginLeft: `${GAP_EM}em`, opacity: q, transform: `translateY(${((1 - q) * 0.12).toFixed(3)}em)`, filter: q < 0.999 ? `blur(${((1 - q) * 10).toFixed(2)}px)` : undefined, color: last ? `color-mix(in srgb, ${acc} ${(tint * 100).toFixed(1)}%, ${ink})` : undefined }}>{w.text}</span>
            );
          })}
        </div>

        <div style={{ position: 'absolute', left: 0, right: 0, top: TITLE_Y + 120, display: 'flex', justifyContent: 'center', opacity: cmd, transform: `translateY(${(1 - cmd) * 24}px)` }}>
          <div style={{ fontFamily: MONO, fontSize: 32, fontWeight: 700, color: a(ink, 0.75), padding: '16px 30px', border: `1.5px solid ${a(ink, 0.18)}`, borderRadius: 14, background: 'rgba(255,255,255,0.5)' }}>
            <span style={{ color: acc }}>{p.chipA}</span>{p.chipB}&nbsp;&nbsp;·&nbsp;&nbsp;<span style={{ color: a(ink, 0.5) }}>{p.chipC}</span>
          </div>
        </div>
      </div>
      <Grain opacity={0.05} blend="overlay" />
    </div>
  );
};
