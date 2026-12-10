// Share sheet (split): title (accent word on at.hero), people row, the hero contact gets a ring + tag on at.hero, Send presses
// on at.send, a paper plane flies off and the hero shows "sent" on at.sent. Text/times in edl.json (type "share").
import React from 'react';
import { EASE, ramp, mix } from '../fx/Polish';
import { springAt } from '../fx/Look';
import { SP, Chrome, at, blurIn, BlurWords, card, Check, H_STYLE, BODY } from '../common';
import { C, a, INTER, MONO } from '../theme';

export const Share: React.FC<SP> = ({ f, t0, p: P }) => {
  const L = at(t0);
  const fDost = L(P.at.hero);
  const fSend = L(P.at.send);
  const fSent = L(P.at.sent);
  const hi = (P.title as [string, boolean][]).findIndex(([, acc]) => acc);
  const ring = ramp(f, fDost, 10, EASE.overshoot);
  const press = f >= fSend ? 1 - 0.1 * Math.sin(Math.min(1, (f - fSend) / 7) * Math.PI) : 1;
  const plane = ramp(f, fSend + 2, 16, EASE.exit);
  const sent = ramp(f, fSent, 10, EASE.overshoot);
  const sheet = springAt(f, 3, { damping: 18, stiffness: 140 });
  const push = 1 + 0.025 * ramp(f, 0, 110, EASE.smooth);
  return (
    <>
      <Chrome right={P.chrome} />
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push.toFixed(5)})`, transformOrigin: '540px 480px' }}>
        <BlurWords f={f} dy={56} blur={16} gap="0.24em" style={{ position: 'absolute', left: 68, top: 110, ...H_STYLE(92, 700) }} words={(P.title as [string, boolean][]).map(([text, acc], i) => ({ text, dur: acc ? 26 : 22, style: acc ? { color: C.mint } : undefined,
          start: i < hi || hi < 0 ? 2 + i * 4 : i === hi ? fDost - 2 : fDost + 2 + (i - hi - 1) * 4 }))} />
        <div style={{ position: 'absolute', left: 70, top: 120 + 96, ...BODY(30, 600), color: C.muted, ...blurIn(f, 8, 14, 14, 6) }}>{P.sub}</div>

        <div style={{ position: 'absolute', left: 70, top: 300, width: 940, height: 560, ...card(36), overflow: 'hidden', opacity: Math.min(1, sheet * 2), transform: `translateY(${((1 - sheet) * 120).toFixed(1)}px)` }}>
          <div style={{ width: 90, height: 8, borderRadius: 4, background: a('#B9F5D8', 0.25), margin: '18px auto 0' }} />
          <div style={{ margin: '22px 34px 0', height: 64, borderRadius: 18, background: a('#000000', 0.25), display: 'flex', alignItems: 'center', padding: '0 22px', ...BODY(26, 600), color: C.dim }}>Search</div>
          <div style={{ display: 'flex', justifyContent: 'space-around', padding: '34px 30px 0' }}>
            {(P.people as [string, string][]).map(([pn, pc], i) => {
              const hero = i === P.heroIdx;
              const ap = blurIn(f, 8 + i * 3, 14, 18, 6);
              return (
                <div key={pn} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, width: 190, ...ap }}>
                  <div style={{ position: 'relative', width: 140, height: 140 }}>
                    {hero && <div style={{ position: 'absolute', inset: -12, borderRadius: '50%', boxShadow: `0 0 0 ${(5 * ring).toFixed(1)}px ${C.mint}, 0 0 40px ${a('#3DDC97', 0.5 * ring)}`, opacity: Math.min(1, ring * 1.5), transform: `scale(${mix(1.25, 1, ring).toFixed(3)})` }} />}
                    <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', background: `linear-gradient(140deg, ${pc}, ${a(pc, 0.55)})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: INTER, fontSize: 56, fontWeight: 900, color: '#0A1A12' }}>{pn[0]}</div>
                    {hero && sent > 0.001 && (
                      <div style={{ position: 'absolute', right: -6, bottom: -6, width: 58, height: 58, borderRadius: 29, background: C.mint, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 0 5px ${C.surface}`, transform: `scale(${sent.toFixed(3)})` }}><Check size={36} color={C.ink} stroke={3.6} /></div>
                    )}
                  </div>
                  <div style={{ ...BODY(28, 700), color: hero ? C.white : C.muted }}>{pn}</div>
                  {hero && <div style={{ fontFamily: MONO, fontSize: 18, fontWeight: 800, letterSpacing: '0.08em', color: '#FFCF7A', padding: '6px 12px', borderRadius: 99, background: a('#FFB84D', 0.14), opacity: ring, marginTop: -4 }}>{P.heroTag}</div>}
                </div>
              );
            })}
          </div>
          {/* send bar */}
          <div style={{ position: 'absolute', left: 34, right: 34, bottom: 34, height: 104, borderRadius: 26, background: sent > 0.5 ? a('#3DDC97', 0.2) : C.mint, boxShadow: sent > 0.5 ? `inset 0 0 0 2px ${C.mint}` : `0 20px 50px -18px ${a('#3DDC97', 0.6)}`, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 18, transform: `scale(${press.toFixed(4)})`, opacity: ramp(f, fDost, 10, EASE.out) }}>
            <span style={{ fontFamily: INTER, fontSize: 40, fontWeight: 900, color: sent > 0.5 ? C.mint : C.ink }}>{sent > 0.5 ? P.sent : P.send}</span>
            <svg width={46} height={46} viewBox="0 0 24 24" fill="none" style={{ transform: `translate(${(plane * 520).toFixed(1)}px, ${(-plane * 420).toFixed(1)}px) rotate(${(-plane * 20).toFixed(1)}deg)`, opacity: 1 - plane * 0.6 }}>
              <path d="M21 3L10 14M21 3l-7 18-4-7-7-4 18-7z" stroke={sent > 0.5 ? C.mint : C.ink} strokeWidth={2.2} strokeLinejoin="round" strokeLinecap="round" />
            </svg>
          </div>
        </div>
      </div>
    </>
  );
};
