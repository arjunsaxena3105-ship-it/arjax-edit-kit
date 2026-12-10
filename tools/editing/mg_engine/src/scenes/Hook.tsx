// Hook (split), example AI Reel 13 0.70-5.15 s. Card: blur-slide (title words y + blur + opacity on one ease-out p, subtitle overlapping).
// "2400" -> ₹2,399 /month blur-slides in (coin SFX 0.86) · "bacha" -> red strike draws through it (pop 1.63) and BACHAO lands mint
// · "3 cheezon" -> the 3 slams (impact 3.88) with the subtitle and three chips.
import React from 'react';
import { interpolate } from 'remotion';
import { EASE, ramp } from '../fx/Polish';
import { BlurWords, Chrome, SP, at, blurIn, words, H_STYLE, label } from '../common';
import { C, a, INTER, HEAD } from '../theme';

export const Hook: React.FC<SP> = ({ f, t0, p }) => {
  const L = at(t0);
  const fPrice = L(p.at.price) - 2;
  const fStrike = L(p.at.strike);
  const fBachao = L(p.at.hero);
  const fThree = L(p.at.number);
  const strike = ramp(f, fStrike, 7, EASE.snappy);
  const dimPrice = 1 - 0.5 * ramp(f, fStrike + 3, 10, EASE.out);
  const slam = ramp(f, fThree, 9, EASE.overshoot);
  const slamO = ramp(f, fThree, 3, EASE.linear);
  const push = 1 + 0.025 * ramp(f, 0, 135, EASE.smooth);
  const chip = (i: number) => blurIn(f, L(p.at.chips) + i * 3, 16, 18, 8);
  return (
    <>
      <Chrome right={p.chrome} />
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push.toFixed(5)})`, transformOrigin: '90px 480px' }}>
        <div style={{ position: 'absolute', left: 90, top: 140, ...label, ...blurIn(f, 1, 16, 14, 6) }}>
          <span style={{ display: 'inline-block', width: 14, height: 14, background: C.mint, marginRight: 16, verticalAlign: '0.05em' }} />
          {p.eyebrow}
        </div>

        {/* price + strike */}
        <div style={{ position: 'absolute', left: 82, top: 196, opacity: dimPrice }}>
          <BlurWords f={f} dy={64} blur={18} gap="0.18em" style={{ ...H_STYLE(196, 700), alignItems: 'baseline' }} words={[
            { text: p.price, start: fPrice, dur: 22, track: [0.02, -0.035] },
            { text: p.unit, start: fPrice + 5, dur: 20, style: { fontFamily: INTER, fontSize: 54, fontWeight: 600, letterSpacing: '-0.01em', color: C.muted } },
          ]} />
        </div>
        <svg width={1080} height={600} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
          <line x1={72} y1={318} x2={72 + 640 * strike} y2={318 - 46 * strike} stroke={C.red} strokeWidth={16} strokeLinecap="round"
            style={{ filter: `drop-shadow(0 0 14px ${a('#FF5A5A', 0.55)})` }} opacity={strike > 0.001 ? 1 : 0} />
        </svg>

        {/* BACHAO: the hero word, longest window, mint */}
        <BlurWords f={f} dy={64} blur={18} style={{ position: 'absolute', left: 86, top: 420, ...H_STYLE(168, 700) }} words={[
          { text: p.hero, start: fBachao, dur: 30, track: [0.03, -0.04], style: { color: C.mint, fontStyle: 'italic' } },
        ]} />

        {/* the 3 slam + subtitle */}
        <div style={{
          position: 'absolute', left: 74, top: 612, width: 210, height: 230, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: HEAD, fontSize: 250, fontWeight: 700, color: C.ink, lineHeight: 1, letterSpacing: '-0.05em',
          background: `linear-gradient(160deg, #6BF0B4, ${C.mint} 55%, ${C.mintD})`, borderRadius: 40,
          boxShadow: `0 0 0 1.5px ${a('#B9F5D8', 0.5)}, 0 30px 80px -20px ${a('#3DDC97', 0.6)}`,
          opacity: slamO, transform: `scale(${interpolate(slam, [0, 1], [1.7, 1]).toFixed(4)}) rotate(${((1 - slam) * -8).toFixed(2)}deg)`,
        }}>{p.number}</div>
        <div style={{ position: 'absolute', left: 324, top: 630 }}>
          <BlurWords f={f} dy={26} blur={9} gap="0.26em" style={{ fontFamily: INTER, fontSize: 56, fontWeight: 700, color: C.white, letterSpacing: '-0.02em' }}
            words={words(p.sub1, L(p.at.sub), 2.4, 20, (w) => (w === p.accent ? { color: C.mint } : undefined))} />
          <BlurWords f={f} dy={26} blur={9} gap="0.26em" style={{ fontFamily: INTER, fontSize: 56, fontWeight: 700, color: C.white, letterSpacing: '-0.02em', marginTop: 8 }}
            words={words(p.sub2, L(p.at.sub) + 9.6, 2.4, 20)} />
          <div style={{ display: 'flex', gap: 14, marginTop: 30 }}>
            {(p.chips as string[]).map((t, i) => (
              <span key={t} style={{
                fontFamily: INTER, fontSize: 28, fontWeight: 800, letterSpacing: '0.06em', color: C.mintL, padding: '10px 20px', borderRadius: 99,
                background: a('#3DDC97', 0.12), boxShadow: `inset 0 0 0 1.5px ${a('#3DDC97', 0.4)}`, ...chip(i),
              }}>{t}</span>
            ))}
          </div>
        </div>
      </div>
    </>
  );
};
