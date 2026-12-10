// Comment-keyword CTA (follows the layout). Card: voice-waveform-live, dark-stage version (1.5px gradient-edge glass capsule).
// The card's rule "with a real voice track the waveform must follow the voice": bar heights read the REAL recorder envelope
// (data.json env, no SFX) sampled at scrolling times (bar i reads frame g-(N-1-i)*1.6), × centre weight sin^0.8 × per-bar jitter,
// silence clamps to a 6px dotted line. the keyword (at.keyword) rises blur->sharp; submit presses 1->0.82->1, the wave
// collapses 12f, the word moves up + shrinks into a mint comment bubble; then the follow note and the DM notification (pop-up SFX 44.12).
import React from 'react';
import { interpolate } from 'remotion';
import { EASE, ramp, mix } from '../fx/Polish';
import { SP, at, cyOf, Chrome, blurIn, BODY, mulberry32 } from '../common';
import { C, a, INTER, MONO, envAt } from '../theme';

const N = 44, SCROLL = 1.6, MAX_H = 128;
const noiseAt = (x: number) => {
  const i = Math.floor(x), fr = x - i;
  const p = mulberry32(i * 7919 + 13)(), q = mulberry32((i + 1) * 7919 + 13)();
  const s = fr * fr * (3 - 2 * fr);
  return p + (q - p) * s;
};
const CAP = { x: 70, w: 940, h: 168 };

export const VoiceCTA: React.FC<SP> = ({ f, t0, k, p }) => {
  const L = at(t0);
  const g = t0 * 30 + f;
  const dy = cyOf(k) - 480;
  const fFree = L(p.at.keyword) - 1;
  const SUBMIT = L(p.at.submit);
  const fNote = L(p.at.note);
  const fDM = L(p.at.dm);
  const submitted = f >= SUBMIT;
  const inT = ramp(f, 0, 14, EASE.snappy);
  const btnPress = interpolate(f, [SUBMIT, SUBMIT + 3, SUBMIT + 9], [1, 0.82, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const collapse = mix(1, 0.06, ramp(f, SUBMIT, 12, EASE.exit));
  const arrowOut = ramp(f, SUBMIT + 1, 6, EASE.exit);
  const checkIn = ramp(f, SUBMIT + 4, 8, EASE.overshoot);
  const toBubble = ramp(f, SUBMIT + 2, 22, EASE.swift);
  const bubbleFill = ramp(f, SUBMIT + 6, 10, EASE.out);
  const posted = ramp(f, SUBMIT + 14, 12, EASE.out);
  const idle = ramp(f, SUBMIT + 14, 14, EASE.swift);

  const bars = Array.from({ length: N }, (_, i) => {
    const st = g - (N - 1 - i) * SCROLL;
    const env = Math.min(1, envAt(st) * 1.15);
    const center = Math.pow(Math.sin((i / (N - 1)) * Math.PI), 0.8);
    const jit = 0.5 + 0.5 * noiseAt(st * 1.7 + i * 0.13);
    return Math.max(6, env * center * jit * MAX_H * collapse);
  });
  const nowEnv = submitted ? 0 : Math.min(1, envAt(g));
  const secs = Math.max(0, Math.min(f, SUBMIT) / 30);
  const timer = `0:${String(Math.floor(secs)).padStart(2, '0')}`;

  const freeP = ramp(f, fFree, 8, EASE.snappy);
  const hint = blurIn(f, 3, 16, 20, 8);
  const hintOut = 1 - ramp(f, fFree - 4, 6, EASE.linear);
  const wordScale = mix(1, 0.62, toBubble);
  const wordY = mix(250, 236, toBubble) + dy;
  const capTop = 470 - CAP.h / 2 + dy + 24 * idle;
  const dm = ramp(f, fDM, 12, EASE.overshoot);
  const dmO = ramp(f, fDM, 6, EASE.out);

  return (
    <>
      <Chrome right={p.chrome} />
      {/* hint before the keyword */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 210 + dy, textAlign: 'center', ...BODY(66, 800), color: a('#F2FBF6', 0.5), letterSpacing: '-0.03em', ...hint, opacity: (hint.opacity as number) * hintOut }}>
        {p.hint}
      </div>

      {/* FREE -> comment bubble */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: wordY, height: 0, display: 'flex', justifyContent: 'center', alignItems: 'flex-start' }}>
        <div style={{ position: 'relative', transform: `translateY(-50%) scale(${wordScale.toFixed(4)})`, opacity: freeP }}>
          <div style={{ position: 'absolute', left: -70, right: -70, top: -34, bottom: -34, borderRadius: 64, borderBottomLeftRadius: mix(64, 18, bubbleFill), background: C.mint, opacity: bubbleFill, boxShadow: `0 30px 70px -26px ${a('#3DDC97', 0.6 * bubbleFill)}` }} />
          <div style={{ position: 'relative', fontFamily: INTER, fontSize: Math.min(190, Math.round(1300 / Math.max(1, String(p.keyword).length))), fontWeight: 900, letterSpacing: '-0.04em', lineHeight: 1, color: bubbleFill > 0 ? `color-mix(in srgb, ${C.ink} ${(bubbleFill * 100).toFixed(0)}%, ${C.mint})` : C.mint, filter: freeP < 1 ? `blur(${((1 - freeP) * 12).toFixed(2)}px)` : undefined, transform: `translateY(${((1 - freeP) * 0.22).toFixed(3)}em)`, textShadow: bubbleFill > 0 ? undefined : `0 0 40px ${a('#3DDC97', 0.45)}` }}>{p.keyword}</div>
        </div>
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 346 + dy, textAlign: 'center', ...BODY(30, 700), color: C.muted, opacity: posted, transform: `translateY(${((1 - posted) * 14).toFixed(1)}px)` }}>
        <span style={{ color: C.mint }}>✓</span>&nbsp; {p.posted}
      </div>

      {/* label */}
      <div style={{ position: 'absolute', left: CAP.x + 24, top: capTop - 56, display: 'flex', alignItems: 'center', gap: 14, ...BODY(28, 700), color: C.muted, opacity: inT * (1 - ramp(f, SUBMIT - 2, 6, EASE.linear)) }}>
        <span style={{ width: 14, height: 14, borderRadius: 7, background: C.mint, boxShadow: `0 0 0 ${(4 + 6 * nowEnv).toFixed(1)}px ${a('#3DDC97', 0.2)}` }} />
        {p.label}
      </div>

      {/* capsule */}
      <div style={{
        position: 'absolute', left: CAP.x, top: capTop, width: CAP.w, height: CAP.h, borderRadius: CAP.h / 2,
        opacity: inT, transform: `scale(${(mix(1.04, 1, inT) * mix(1, 0.94, idle)).toFixed(4)})`, filter: inT < 1 ? `blur(${((1 - inT) * 6).toFixed(2)}px)` : undefined,
        background: `linear-gradient(180deg, ${a('#1A3A2C', 0.92)}, ${a('#0E2118', 0.92)})`,
        boxShadow: `inset 0 1.5px 0 ${a('#B9F5D8', 0.35)}, inset 0 0 0 1.5px ${a('#3DDC97', 0.28)}, 0 40px 80px -30px rgba(0,0,0,0.9), 0 0 ${(30 + 40 * nowEnv).toFixed(0)}px ${a('#3DDC97', 0.12 + 0.12 * nowEnv)}`,
        display: 'flex', alignItems: 'center', padding: '0 30px', gap: 22, boxSizing: 'border-box',
      }}>
        <div style={{ position: 'relative', width: 108, height: 108, flex: 'none' }}>
          {[0, 1].map((q) => <div key={q} style={{ position: 'absolute', inset: -(8 + (12 + q * 12) * nowEnv), borderRadius: '50%', background: a('#3DDC97', (0.16 - q * 0.07) * Math.min(1, nowEnv * 1.6)) }} />)}
          <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', background: idle > 0 ? `color-mix(in srgb, #3A4D44 ${(idle * 100).toFixed(0)}%, ${C.mint})` : `linear-gradient(160deg, #6BF0B4, ${C.mintD})`, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `inset 0 1.5px 0 rgba(255,255,255,0.35)` }}>
            <svg width={50} height={50} viewBox="0 0 24 24" fill="none"><rect x={8.5} y={3} width={7} height={12} rx={3.5} fill={C.ink} /><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0" stroke={C.ink} strokeWidth={2} strokeLinecap="round" /><path d="M12 18v3M9 21h6" stroke={C.ink} strokeWidth={2} strokeLinecap="round" /></svg>
          </div>
        </div>
        <div style={{ flex: 1, height: 150, display: 'flex', alignItems: 'center', gap: 5, overflow: 'hidden', WebkitMaskImage: 'linear-gradient(90deg, transparent 0%, #000 14%, #000 100%)', maskImage: 'linear-gradient(90deg, transparent 0%, #000 14%, #000 100%)' }}>
          {bars.map((h, i) => {
            const age = i / (N - 1);
            const quiet = h <= 7 || collapse < 0.25;
            return <div key={i} style={{ flex: 1, height: h, borderRadius: 99, background: quiet ? a('#B9F5D8', 0.3) : `linear-gradient(180deg, ${a('#B9F5D8', 0.55 + 0.45 * age)} 0%, ${a('#3DDC97', 0.65 + 0.35 * age)} 50%, ${a('#B9F5D8', 0.55 + 0.45 * age)} 100%)`, boxShadow: !quiet && i === N - 1 && !submitted ? `0 0 14px ${a('#3DDC97', 0.6)}` : undefined }} />;
          })}
        </div>
        <div style={{ ...BODY(28, 700), color: C.muted, fontVariantNumeric: 'tabular-nums', width: 62, textAlign: 'right', flex: 'none' }}>{timer}</div>
        <div style={{ position: 'relative', width: 108, height: 108, borderRadius: 54, flex: 'none', overflow: 'hidden', background: `linear-gradient(180deg, #F2FBF6, #CFE9DC)`, transform: `scale(${btnPress.toFixed(4)})`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <svg width={48} height={48} viewBox="0 0 24 24" style={{ position: 'absolute', opacity: 1 - arrowOut, transform: `translateY(${(-30 * arrowOut).toFixed(2)}px)` }}><path d="M12 20V5M12 5l-6.5 6.5M12 5l6.5 6.5" stroke={C.ink} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
          {checkIn > 0.001 && <svg width={50} height={50} viewBox="0 0 24 24" style={{ position: 'absolute', opacity: Math.min(1, checkIn * 1.4), transform: `translateY(${(16 * (1 - checkIn)).toFixed(2)}px) scale(${(0.7 + 0.3 * checkIn).toFixed(3)})` }}><path d="M5.5 12.5l4.2 4.2L18.5 7.8" stroke={C.ink} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>}
        </div>
      </div>

      {/* follow note (the follow line wasn't recorded, so it lives here as text) */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 640 + dy, display: 'flex', justifyContent: 'center', ...blurIn(f, fNote, 14, 18, 8) }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14, padding: '14px 26px', borderRadius: 99, background: a('#FFC94D', 0.12), boxShadow: `inset 0 0 0 1.5px ${a('#FFC94D', 0.5)}`, ...BODY(30, 700), color: '#FFE39A' }}>
          <svg width={34} height={34} viewBox="0 0 24 24" fill="none"><circle cx={10} cy={8} r={4} stroke="#FFE39A" strokeWidth={2} /><path d="M3 20c0-3.5 3-6 7-6s7 2.5 7 6M19 8v6M16 11h6" stroke="#FFE39A" strokeWidth={2} strokeLinecap="round" /></svg>
          {p.note}
        </div>
      </div>

      {/* DM notification */}
      <div style={{ position: 'absolute', left: 110, right: 110, top: 740 + dy, height: 128, borderRadius: 30, display: 'flex', alignItems: 'center', gap: 22, padding: '0 26px', boxSizing: 'border-box', background: a('#F2FBF6', 0.96), boxShadow: '0 30px 60px -20px rgba(0,0,0,0.85)', opacity: dmO, transform: `translateY(${((1 - dm) * -40).toFixed(1)}px) scale(${mix(0.9, 1, dm).toFixed(4)})` }}>
        <div style={{ width: 80, height: 80, borderRadius: 40, flex: 'none', background: `linear-gradient(140deg, ${C.mint}, #1A7A55)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: INTER, fontSize: 38, fontWeight: 900, color: C.ink }}>{String(p.dmName).replace(/[^a-z0-9]/gi, '').charAt(0).toUpperCase()}</div>
        <div style={{ flex: 1 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: INTER, fontSize: 28, fontWeight: 800, color: '#0A1A12' }}><span>{p.dmName}</span><span style={{ fontSize: 22, fontWeight: 600, color: '#5B7468' }}>now</span></div>
          <div style={{ fontFamily: INTER, fontSize: 28, fontWeight: 600, color: '#2A4136', marginTop: 4 }}>{p.dmText}</div>
        </div>
        <span style={{ fontFamily: MONO, fontSize: 20, fontWeight: 800, color: '#12A26A', letterSpacing: '0.1em' }}>DM</span>
      </div>
    </>
  );
};
