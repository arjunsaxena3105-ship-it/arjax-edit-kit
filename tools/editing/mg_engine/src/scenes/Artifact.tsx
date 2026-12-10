// App / artifact (split): lead line + headline -> the prompt bubble -> a small app window builds -> one new entry is typed and
// added, the total digit-rolls totalFrom -> totalTo and one category bar grows -> stamp. All text/times in edl.json (type "app").
import React from 'react';
import { EASE, ramp, mix } from '../fx/Polish';
import { springAt } from '../fx/Look';
import { SP, Chrome, at, blurIn, BlurWords, card, Check, H_STYLE, BODY, label } from '../common';
import { C, a, INTER, MONO, HEAD } from '../theme';

const Roll: React.FC<{ from: string; to: string; p: number; size: number; color: string }> = ({ from, to, p, size, color }) => (
  <span style={{ display: 'inline-flex', fontFamily: HEAD, fontWeight: 700, fontSize: size, color, letterSpacing: '-0.03em', lineHeight: 1, fontVariantNumeric: 'tabular-nums' }}>
    {to.split('').map((ch, i) => {
      const fc = from[i] ?? ch;
      if (fc === ch || !/\d/.test(ch)) return <span key={i}>{ch}</span>;
      const d0 = +fc, d1 = +ch, steps = (d1 - d0 + 10) % 10;
      const y = -steps * p;
      return (
        <span key={i} style={{ display: 'inline-block', height: size, overflow: 'hidden' }}>
          <span style={{ display: 'block', transform: `translateY(${(y * size).toFixed(2)}px)`, filter: p > 0.02 && p < 0.98 ? 'blur(1.2px)' : undefined }}>
            {Array.from({ length: steps + 1 }, (_, k) => <span key={k} style={{ display: 'block', height: size }}>{(d0 + k) % 10}</span>)}
          </span>
        </span>
      );
    })}
  </span>
);

export const Artifact: React.FC<SP> = ({ f, t0, p }) => {
  const L = at(t0);
  const fHead = L(p.at.title) - 2;
  const fFree = L(p.at.accent);
  const fBubble = L(p.at.bubble);
  const fWin = L(p.at.window) - 1;
  const fType = L(p.at.type);
  const fAdd = L(p.at.add);
  const fStamp = L(p.at.stamp);
  const win = springAt(f, fWin, { damping: 16, stiffness: 140 });
  const winO = ramp(f, fWin, 8, EASE.out);
  const entry: string = p.newEntry[0];
  const typed = Math.max(0, Math.min(entry.length, Math.floor((f - fType) / 2)));
  const addPress = f >= fAdd ? 1 - 0.14 * Math.sin(Math.min(1, (f - fAdd) / 6) * Math.PI) : 1;
  const row = ramp(f, fAdd + 2, 12, EASE.snappy);
  const roll = ramp(f, fAdd + 3, 14, EASE.swift);
  const stamp = ramp(f, fStamp, 10, EASE.overshoot);
  const push = 1 + 0.03 * ramp(f, 0, 210, EASE.smooth);
  const bubble = blurIn(f, fBubble, 16, 22, 8);
  const bubbleUp = ramp(f, fWin - 2, 14, EASE.swift);
  return (
    <>
      <Chrome right={p.chrome} />
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push.toFixed(5)})`, transformOrigin: '540px 520px' }}>
        {/* subtitle line spoken first (11.05-11.95), so the panel isn't empty before "Artifacts" */}
        <BlurWords f={f} dy={26} blur={9} gap="0.26em" style={{ position: 'absolute', left: 72, top: 100, fontFamily: INTER, fontSize: 54, fontWeight: 700, letterSpacing: '-0.02em', color: C.muted }}
          words={(p.lead as [string, number][]).map(([w, t]) => ({ text: w as string, start: L(t as number) - 1, dur: 20, style: w === p.leadAccent ? { color: C.mint } : undefined }))} />
        <BlurWords f={f} dy={56} blur={16} gap="0.26em" style={{ position: 'absolute', left: 68, top: 176, ...H_STYLE(96, 700) }} words={[
          { text: p.title, start: fHead, dur: 22 },
          { text: p.titleMid, start: fHead + 4, dur: 22, style: { color: C.muted, fontWeight: 500 } },
          { text: p.titleAccent, start: fFree, dur: 26, style: { color: C.mint }, track: [0.04, -0.035] },
        ]} />

        {/* the prompt bubble (user, right aligned) */}
        <div style={{ position: 'absolute', right: 72, top: 294, maxWidth: 780, padding: '20px 30px', borderRadius: 30, borderBottomRightRadius: 10, background: C.mint, ...BODY(34, 700), color: C.ink, lineHeight: 1.25, ...bubble, transform: `${bubble.transform} translateY(${(-6 * bubbleUp).toFixed(1)}px) scale(${mix(1, 0.86, bubbleUp).toFixed(4)})`, transformOrigin: '100% 0%' }}>
          {p.prompt}
        </div>

        {/* the artifact window */}
        <div style={{ position: 'absolute', left: 70, top: 388, width: 940, height: 500, ...card(30), overflow: 'hidden', opacity: winO, transform: `translateY(${((1 - win) * 60).toFixed(1)}px) scale(${mix(0.92, 1, win).toFixed(4)})`, filter: winO < 1 ? `blur(${((1 - winO) * 8).toFixed(2)}px)` : undefined }}>
          <div style={{ height: 64, display: 'flex', alignItems: 'center', gap: 12, padding: '0 26px', borderBottom: `1.5px solid ${C.line}` }}>
            {['#FF6B6B', '#FFC94D', C.mint].map((c) => <span key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c, opacity: 0.8 }} />)}
            <span style={{ marginLeft: 14, ...BODY(26, 700) }}>{p.appName}</span>
            <span style={{ marginLeft: 'auto', fontFamily: MONO, fontSize: 20, fontWeight: 700, letterSpacing: '0.12em', color: C.dim }}>ARTIFACT</span>
          </div>
          <div style={{ display: 'flex', padding: '26px 30px', gap: 34 }}>
            <div style={{ width: 360 }}>
              <div style={{ ...BODY(24, 600), color: C.muted }}>{p.totalLabel}</div>
              <div style={{ marginTop: 8 }}><span style={{ fontFamily: HEAD, fontSize: 92, fontWeight: 700, color: C.white }}>{p.currency}</span><Roll from={p.totalFrom} to={p.totalTo} p={roll} size={92} color={C.white} /></div>
              <div style={{ marginTop: 22, display: 'flex', flexDirection: 'column', gap: 14 }}>
                {(p.cats as [string, number][]).map(([cn, cv], i) => {
                  const v = cv + (i === p.growCat ? p.growBy * roll : 0);
                  const grow = ramp(f, fWin + 6 + i * 3, 16, EASE.snappy);
                  return (
                    <div key={cn}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', ...BODY(20, 600), color: C.muted }}><span>{cn}</span><span>{p.currency}{Math.round(v).toLocaleString('en-IN')}</span></div>
                      <div style={{ height: 10, borderRadius: 5, background: a('#B9F5D8', 0.1), marginTop: 6 }}>
                        <div style={{ width: `${(v / p.catMax) * 100 * grow}%`, height: '100%', borderRadius: 5, background: i === p.growCat ? C.mint : a('#3DDC97', 0.55) }} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
            <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
              {/* input row */}
              <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
                <div style={{ flex: 1, height: 64, borderRadius: 16, background: a('#000000', 0.25), boxShadow: `inset 0 0 0 1.5px ${f >= fType && f < fAdd + 4 ? a('#3DDC97', 0.6) : C.line}`, display: 'flex', alignItems: 'center', padding: '0 18px', gap: 10, ...BODY(26, 600) }}>
                  {f < fAdd + 3 ? <>
                    <span style={{ color: typed ? C.white : C.dim }}>{typed ? entry.slice(0, typed) : 'Item'}</span>
                    {f >= fType && <span style={{ marginLeft: 'auto', color: typed >= entry.length ? C.white : C.dim }}>{typed >= entry.length ? p.newEntry[2] : p.currency}</span>}
                  </> : <span style={{ color: C.dim }}>Item</span>}
                </div>
                <div style={{ height: 64, padding: '0 22px', borderRadius: 16, background: C.mint, color: C.ink, display: 'flex', alignItems: 'center', ...BODY(26, 800), transform: `scale(${addPress.toFixed(4)})` }}>+ Add</div>
              </div>
              {/* entries: the new one slides in on top */}
              <div style={{ marginTop: 18, position: 'relative' }}>
                {[{ n: p.newEntry[0] as string, d: p.newEntry[1] as string, v: p.newEntry[2] as string, isNew: true }, ...(p.entries as string[][]).map(([n, d, v]) => ({ n, d, v, isNew: false }))].map((e, i) => {
                  const y = e.isNew ? 0 : (i - 1 + row) * 70;
                  return (
                    <div key={e.n} style={{
                      position: 'absolute', left: 0, right: 0, top: y, height: 62, borderRadius: 14, display: 'flex', alignItems: 'center', padding: '0 16px', gap: 12,
                      background: e.isNew ? a('#3DDC97', 0.12 + 0.1 * Math.exp(-Math.max(0, f - fAdd - 4) / 8)) : a('#B9F5D8', 0.04),
                      boxShadow: e.isNew ? `inset 0 0 0 1.5px ${a('#3DDC97', 0.5)}` : 'none',
                      opacity: e.isNew ? row : 1, transform: e.isNew ? `translateY(${((1 - row) * -30).toFixed(1)}px) scale(${mix(0.96, 1, row).toFixed(4)})` : undefined,
                    }}>
                      <span style={{ ...BODY(24, 700) }}>{e.n}</span>
                      <span style={{ ...BODY(18, 600), color: C.dim }}>{e.d}</span>
                      <span style={{ marginLeft: 'auto', ...BODY(24, 800), color: e.isNew ? C.mint : C.white }}>{e.v}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>

        {/* free plan stamp */}
        <div style={{ position: 'absolute', right: 40, top: 360, padding: '14px 24px', borderRadius: 16, background: C.ink, boxShadow: `inset 0 0 0 3px ${C.mint}, 0 20px 40px -12px rgba(0,0,0,0.7)`, display: 'flex', alignItems: 'center', gap: 10, opacity: Math.min(1, stamp * 2), transform: `rotate(${mix(-18, -7, stamp).toFixed(2)}deg) scale(${mix(1.8, 1, stamp).toFixed(4)})` }}>
          <Check size={36} stroke={3.4} />
          <span style={{ fontFamily: INTER, fontSize: 32, fontWeight: 900, letterSpacing: '0.04em', color: C.mint }}>{p.stamp}</span>
        </div>
      </div>
    </>
  );
};
