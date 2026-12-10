// Slides (split): the prompt types itself, send, then a 3-slide deck deals in; the ready chip lands on at.ready.
import React from 'react';
import { EASE, ramp, mix } from '../fx/Polish';
import { springAt } from '../fx/Look';
import { SP, Chrome, at, blurIn, card, Check, BODY } from '../common';
import { C, a, HEAD, INTER, MONO } from '../theme';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const Slide: React.FC<{ i: number; p: any }> = ({ i, p }) => {
  const base: React.CSSProperties = { position: 'absolute', inset: 0, borderRadius: 18, overflow: 'hidden', background: i === 0 ? `linear-gradient(150deg, #0E2A1F, #07150F)` : '#F4FAF6', padding: 28, boxSizing: 'border-box' };
  if (i === 0) return (
    <div style={base}>
      <div style={{ width: 54, height: 8, borderRadius: 4, background: C.mint }} />
      <div style={{ fontFamily: HEAD, fontSize: 46, fontWeight: 700, color: C.white, lineHeight: 1.02, marginTop: 34, letterSpacing: '-0.03em', whiteSpace: 'pre-line' }}>{p.deckTitle}</div>
      <div style={{ fontFamily: INTER, fontSize: 17, fontWeight: 600, color: C.muted, marginTop: 16 }}>{p.deckSub}</div>
      <div style={{ position: 'absolute', right: -40, bottom: -40, width: 180, height: 180, borderRadius: 90, background: a('#3DDC97', 0.25) }} />
    </div>
  );
  if (i === 1) return (
    <div style={base}>
      <div style={{ fontFamily: HEAD, fontSize: 26, fontWeight: 700, color: '#0A1A12', letterSpacing: '-0.02em' }}>{p.chartTitle}</div>
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 18, height: 150, marginTop: 22 }}>
        {[0.35, 0.52, 0.7, 0.92].map((h, k) => <div key={k} style={{ flex: 1, height: `${h * 100}%`, borderRadius: 8, background: k === 3 ? C.mintD : a('#12A26A', 0.35) }} />)}
      </div>
    </div>
  );
  return (
    <div style={base}>
      <div style={{ fontFamily: HEAD, fontSize: 26, fontWeight: 700, color: '#0A1A12', letterSpacing: '-0.02em' }}>{p.listTitle}</div>
      {(p.bullets as string[]).map((t) => (
        <div key={t} style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 20, fontFamily: INTER, fontSize: 21, fontWeight: 600, color: '#1F3A2E' }}>
          <span style={{ width: 12, height: 12, borderRadius: 6, background: C.mintD }} />{t}
        </div>
      ))}
    </div>
  );
};

export const Slides: React.FC<SP> = ({ f, t0, p }) => {
  const L = at(t0);
  const PROMPT: string = p.prompt;
  const typeStart = 4;
  const chars = Math.max(0, Math.min(PROMPT.length, Math.floor((f - typeStart) * 2.0)));
  const typing = chars < PROMPT.length;
  const send = L(p.at.send);
  const press = f >= send ? 1 - 0.16 * Math.sin(Math.min(1, (f - send) / 7) * Math.PI) : 1;
  const sent = ramp(f, send, 8, EASE.out);
  const deal = (i: number) => springAt(f, L(p.at.deal) + i * 4, { damping: 14, stiffness: 120 });
  const ready = L(p.at.ready);
  const push = 1 + 0.03 * ramp(f, 0, 90, EASE.smooth);
  return (
    <>
      <Chrome right={p.chrome} />
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push.toFixed(5)})`, transformOrigin: '540px 520px' }}>
        {/* prompt box */}
        <div style={{ position: 'absolute', left: 70, right: 70, top: 120, height: 150, ...card(32), display: 'flex', alignItems: 'center', padding: '0 30px 0 36px', gap: 24, boxSizing: 'border-box', ...blurIn(f, 0, 12, 20, 8), transform: `translateY(${(-26 * sent).toFixed(1)}px) scale(${mix(1, 0.94, sent).toFixed(4)})` }}>
          <div style={{ flex: 1, ...BODY(38, 600), lineHeight: 1.25 }}>
            {PROMPT.slice(0, chars)}
            {(typing || Math.floor(f / 8) % 2 === 0) && f < send + 4 && <span style={{ display: 'inline-block', width: 4, height: 40, background: C.mint, marginLeft: 4, verticalAlign: '-6px', borderRadius: 2 }} />}
          </div>
          <div style={{ width: 84, height: 84, borderRadius: 42, flex: 'none', background: chars > 6 ? C.mint : a('#B9F5D8', 0.15), display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${press.toFixed(4)})`, boxShadow: f >= send ? `0 0 0 ${(12 * (1 - sent)).toFixed(1)}px ${a('#3DDC97', 0.25)}` : 'none' }}>
            <svg width={40} height={40} viewBox="0 0 24 24"><path d="M12 19V5M12 5l-6 6M12 5l6 6" stroke={C.ink} strokeWidth={2.8} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
          </div>
        </div>

        {/* deck deals in */}
        {[{ x: -262, r: -9, slide: 1 }, { x: 262, r: 9, slide: 2 }, { x: 0, r: 0, slide: 0 }].map((c, i) => {
          const s = deal(i); // side cards first, the cover lands on top last
          return (
            <div key={i} style={{
              position: 'absolute', left: 540 - 200 + c.x, top: 360 + (c.x === 0 ? -14 : 18), width: 400, height: 250, zIndex: c.x === 0 ? 3 : 1,
              opacity: Math.min(1, s * 2.2), transform: `translateY(${((1 - s) * 260).toFixed(1)}px) rotate(${(c.r * s + (1 - s) * (c.r * 2.4 + (i - 1) * 6)).toFixed(2)}deg) scale(${mix(0.8, 1, s).toFixed(4)})`,
              boxShadow: '0 40px 70px -24px rgba(0,0,0,0.85), 0 0 0 1.5px rgba(185,245,216,0.18)', borderRadius: 18,
            }}><Slide i={c.slide} p={p} /></div>
          );
        })}

        {/* ready chip */}
        <div style={{ position: 'absolute', left: 0, right: 0, top: 690, display: 'flex', justifyContent: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16, padding: '18px 34px', borderRadius: 99, background: a('#3DDC97', 0.14), boxShadow: `inset 0 0 0 2px ${a('#3DDC97', 0.5)}`, ...blurIn(f, ready, 14, 20, 8), transform: `${blurIn(f, ready, 14, 20, 8).transform} scale(${(1 + 0.12 * Math.exp(-Math.max(0, f - ready) / 4) * (f >= ready ? 1 : 0)).toFixed(4)})` }}>
            <Check size={44} />
            <span style={{ fontFamily: INTER, fontSize: 42, fontWeight: 800, color: C.white, letterSpacing: '-0.02em' }}>{p.ready}</span>
            <span style={{ fontFamily: MONO, fontSize: 26, fontWeight: 700, color: C.mint, letterSpacing: '0.1em', marginLeft: 6 }}>{p.badge}</span>
          </div>
        </div>
      </div>
    </>
  );
};
