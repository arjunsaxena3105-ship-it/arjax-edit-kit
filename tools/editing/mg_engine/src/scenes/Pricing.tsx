// Comparison table (split): rows build one by one; at.highlight lights highlightRow (✗ shakes in, ✓ pops); chips point at the paid
// column; at.other dims it and the stamp slams onto the free column at at.stamp; at.pulse pulses the free ticks. Text/times in edl.json.
import React from 'react';
import { EASE, ramp, mix } from '../fx/Polish';
import { SP, Chrome, at, blurIn, BlurWords, card, Check, Cross, H_STYLE, BODY } from '../common';
import { C, a, INTER, MONO, HEAD } from '../theme';

const X = 70, WID = 940, FEAT = 380, FREEW = 250, PROW = WID - FEAT - FREEW;
const FREE_CX = X + FEAT + FREEW / 2, PRO_CX = X + FEAT + FREEW + PROW / 2;
const TOP = 236, HEAD_H = 104, ROW = 84;

const Laptop: React.FC = () => (
  <svg width={38} height={38} viewBox="0 0 24 24" fill="none"><rect x={4} y={5} width={16} height={11} rx={1.6} stroke={C.mint} strokeWidth={2} /><path d="M2 19h20" stroke={C.mint} strokeWidth={2} strokeLinecap="round" /><path d="M10 9.5l-2 1.5 2 1.5M14 9.5l2 1.5-2 1.5" stroke={C.mint} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round" /></svg>
);
const Case: React.FC = () => (
  <svg width={38} height={38} viewBox="0 0 24 24" fill="none"><rect x={3} y={7} width={18} height={13} rx={2} stroke={C.mint} strokeWidth={2} /><path d="M9 7V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5V7M3 12.5h18" stroke={C.mint} strokeWidth={2} /></svg>
);

export const Pricing: React.FC<SP> = ({ f, t0, p }) => {
  const L = at(t0);
  const fCode = L(p.at.highlight);
  const fOther = L(p.at.other);
  const fStamp = L(p.at.stamp);
  const fKaam = L(p.at.pulse);
  const code = ramp(f, fCode, 8, EASE.snappy);
  const glitch = f >= fCode && f < fCode + 5 ? Math.sin((f - fCode) * 9) : 0;
  const dimPro = 1 - 0.5 * ramp(f, fOther, 10, EASE.out);
  const freeGlow = ramp(f, fOther, 12, EASE.out);
  const stamp = ramp(f, fStamp, 9, EASE.overshoot);
  const push = 1 + 0.03 * ramp(f, 0, 250, EASE.smooth);
  const rows = (p.rows as string[][]).map(([n, free, pro]) => ({ n, free, pro }));
  const cell = (v: string, col: 'free' | 'pro', i: number) => {
    const isCode = i === p.highlightRow;
    if (v === 'y') {
      const pulse = col === 'free' ? Math.exp(-Math.max(0, f - (fKaam + i * 3)) / 5) * (f >= fKaam + i * 3 ? 1 : 0) : 0;
      const pop = isCode ? ramp(f, fCode + 3, 8, EASE.overshoot) : 1;
      return <div style={{ transform: `scale(${((1 + 0.35 * pulse) * pop).toFixed(3)})`, opacity: isCode ? Math.min(1, pop * 2) : 1 }}><Check size={44} stroke={3.2} /></div>;
    }
    if (v === 'n') {
      const p = ramp(f, fCode, 6, EASE.snappy);
      const shake = f >= fCode && f < fCode + 10 ? Math.sin((f - fCode) * 2.4) * 8 * (1 - (f - fCode) / 10) : 0;
      return <div style={{ opacity: p, transform: `translateX(${shake.toFixed(1)}px) scale(${mix(1.6, 1, p).toFixed(3)})` }}><Cross size={44} stroke={3.2} /></div>;
    }
    return <span style={{ ...BODY(col === 'free' ? 34 : 28, 800), color: col === 'free' ? C.white : C.mintL }}>{v}</span>;
  };
  const chip = (start: number) => blurIn(f, start, 14, 22, 8);
  return (
    <>
      <Chrome right={p.chrome} />
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push.toFixed(5)})`, transformOrigin: '540px 500px' }}>
        <BlurWords f={f} dy={56} blur={16} gap="0.24em" style={{ position: 'absolute', left: 68, top: 104, ...H_STYLE(100, 700) }} words={(p.title as [string, boolean][]).map(([text, acc], i, all) => ({ text, start: 2 + i * 4, dur: i === all.length - 1 ? 26 : 22, style: acc ? { color: C.mint } : undefined }))} />

        <div style={{ position: 'absolute', left: X, top: TOP, width: WID, height: HEAD_H + ROW * rows.length + 10, ...card(28), overflow: 'hidden', ...blurIn(f, 4, 14, 30, 10) }}>
          {/* free column glow on "otherwise" */}
          <div style={{ position: 'absolute', left: FEAT, top: 0, width: FREEW, bottom: 0, background: a('#3DDC97', 0.06 + 0.12 * freeGlow), boxShadow: `inset 0 0 0 ${(2 * freeGlow).toFixed(1)}px ${a('#3DDC97', 0.7)}` }} />
          {/* header */}
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: HEAD_H, borderBottom: `1.5px solid ${C.line}` }}>
            <div style={{ position: 'absolute', left: 30, top: 38, fontFamily: MONO, fontSize: 20, fontWeight: 700, letterSpacing: '0.14em', color: C.dim }}>FEATURE</div>
            <div style={{ position: 'absolute', left: FEAT, width: FREEW, top: 18, textAlign: 'center' }}>
              <div style={{ ...BODY(30, 800) }}>{p.free[0]}</div><div style={{ fontFamily: HEAD, fontSize: 30, fontWeight: 700, color: C.mint }}>{p.free[1]}</div>
            </div>
            <div style={{ position: 'absolute', left: FEAT + FREEW, width: PROW, top: 18, textAlign: 'center', opacity: dimPro }}>
              <div style={{ ...BODY(30, 800) }}>{p.pro[0]}</div><div style={{ fontFamily: HEAD, fontSize: 30, fontWeight: 700, color: C.white }}>{p.pro[1]}<span style={{ fontSize: 20, color: C.muted }}>{p.pro[2]}</span></div>
            </div>
          </div>
          {rows.map((r, i) => {
            const rIn = blurIn(f, 10 + i * 4, 14, 18, 8);
            const isCode = i === p.highlightRow;
            return (
              <div key={r.n} style={{ position: 'absolute', left: 0, right: 0, top: HEAD_H + i * ROW, height: ROW, borderBottom: i < rows.length - 1 ? `1px solid ${C.line}` : 'none', ...rIn }}>
                {isCode && <div style={{ position: 'absolute', inset: 6, borderRadius: 16, background: a('#3DDC97', 0.08 * code), boxShadow: `inset 0 0 0 2px ${a('#3DDC97', 0.65 * code)}, 0 0 30px ${a('#3DDC97', 0.25 * code)}` }} />}
                <div style={{ position: 'absolute', left: 30, top: 0, height: ROW, display: 'flex', alignItems: 'center', ...BODY(32, 700), textShadow: glitch ? `${(glitch * 5).toFixed(1)}px 0 rgba(255,60,60,0.8), ${(-glitch * 5).toFixed(1)}px 0 rgba(60,240,255,0.8)` : undefined }}>
                  {isCode && <span style={{ fontFamily: MONO, fontSize: 26, color: C.mint, marginRight: 12 }}>{'>_'}</span>}{r.n}
                </div>
                <div style={{ position: 'absolute', left: FEAT, width: FREEW, top: 0, height: ROW, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{cell(r.free, 'free', i)}</div>
                <div style={{ position: 'absolute', left: FEAT + FREEW, width: PROW, top: 0, height: ROW, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: dimPro }}>{cell(r.pro, 'pro', i)}</div>
              </div>
            );
          })}
        </div>

        {/* who needs Pro: khud / client chips under the Pro column */}
        {(p.chips as [string, string, number][]).slice(0, 2).map(([ic, t, st]) => ({ s: L(st), icon: ic === 'case' ? <Case /> : <Laptop />, t })).map((c, i) => (
          <div key={c.t} style={{ position: 'absolute', left: i === 0 ? 80 : 550, top: 728, width: 450, height: 84, borderRadius: 20, display: 'flex', alignItems: 'center', gap: 14, padding: '0 20px', boxSizing: 'border-box', background: C.surface, boxShadow: `inset 0 0 0 1.5px ${a('#3DDC97', 0.4)}, 0 18px 40px -16px rgba(0,0,0,0.8)`, ...chip(c.s), opacity: (chip(c.s).opacity as number) * dimPro }}>
            {c.icon}<span style={{ ...BODY(30, 800) }}>{c.t}</span>
            <span style={{ marginLeft: 'auto', fontFamily: MONO, fontSize: 20, fontWeight: 800, color: C.mint }}>{p.chipTag}</span>
          </div>
        ))}

        {/* FREE ✓ stamp onto the free column */}
        <div style={{ position: 'absolute', left: FREE_CX - 170, top: TOP + 150, width: 340, height: 150, borderRadius: 26, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14, background: a('#06100C', 0.92), boxShadow: `inset 0 0 0 5px ${C.mint}, 0 0 60px ${a('#3DDC97', 0.45)}, 0 30px 60px -20px rgba(0,0,0,0.9)`, opacity: Math.min(1, stamp * 2.2), transform: `rotate(${mix(-22, -9, stamp).toFixed(2)}deg) scale(${mix(2.0, 1, stamp).toFixed(4)})` }}>
          <span style={{ fontFamily: INTER, fontSize: 84, fontWeight: 900, color: C.mint, letterSpacing: '0.02em' }}>{p.stamp}</span>
          <Check size={74} stroke={3.6} />
        </div>
      </div>
    </>
  );
};
