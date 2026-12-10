// Numbered items (full screen). Card: beat-step-list-theme-cycle, portrait adaptation. Config: edl.json "lists".
// One persistent list across all its windows (scenes of type "list" with the same "list" name); each beat time steps it
// exactly one row (put the beat on the item word). themes[0] = the state before the first beat, themes[i] = item i. Row / pill colour / field colour / counter all read the
// SAME clock: jump in the first 6f of the beat (ease-out ^3.2), then fully still. Pill = lens: the list outside is dim white,
// the copy inside the pill is dark ink in that theme's font, so a word only changes when it crosses the pill edge.
import React from 'react';
import { interpolate } from 'remotion';
import { EASE, SpeedBlur, Grain, Vignette, mix, ramp, velocity } from '../fx/Polish';
import { SP, Chrome } from '../common';
import { C, a, HEAD, INTER, MONO } from '../theme';

const JUMP = 6;
const ROW_H = 168;
const FS = 118;
const CY = 860;
const PAD = 70;
const PILL_H = 150;

type Theme = { sub: string; pill: string; bg: string; ink: string; font: 'head' | 'inter' | 'mono'; weight: number; ls: number };
const FAM = { head: HEAD, inter: INTER, mono: MONO };

let ctx: CanvasRenderingContext2D | null = null;
const measure = (text: string, family: string, weight: number, size: number, ls: number) => {
  if (!ctx) ctx = document.createElement('canvas').getContext('2d');
  if (!ctx) return text.length * size * 0.6;
  ctx.font = `${weight} ${size}px ${family}`;
  return ctx.measureText(text).width + ls * size * (text.length - 1);
};

const snap = (t: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, t)), 3.2);
const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mixRgb = (x: string, y: string, t: number) => hex(x).map((v, i) => Math.round(v + (hex(y)[i] - v) * t));
const css = (c: number[], al = 1) => (al >= 1 ? `rgb(${c.join(',')})` : `rgba(${c.join(',')},${al.toFixed(3)})`);
const lighten = (c: number[], k: number) => c.map((v) => Math.round(v + (255 - v) * k));
const darken = (c: number[], k: number) => c.map((v) => Math.round(v * (1 - k)));

// one clock in GLOBAL frames: beats fired + in-beat progress
const clock = (g: number, BEATS: number[]) => {
  let beat = 0;
  BEATS.forEach((b) => { if (g >= b * 30) beat += 1; });
  const since = beat === 0 ? 99 : g - BEATS[beat - 1] * 30;
  const tIn = beat === 0 ? 1 : snap(since / JUMP);
  const step = beat === 0 ? 0 : beat - 1 + tIn;
  return { beat, tIn, step, since };
};

export const ListBeat: React.FC<SP> = ({ f, t0, p }) => {
  const BEATS: number[] = p.beats;
  const WORDS: string[] = p.words;
  const START_IDX: number = p.startIdx;
  const THEMES: Theme[] = p.themes;
  const g = t0 * 30 + f; // global frame
  const { beat, tIn, step, since } = clock(g, BEATS);
  const listY = -step * ROW_H;
  const vy = velocity((x) => -clock(x, BEATS).step * ROW_H, g);
  const prev = THEMES[Math.max(0, beat - 1)];
  const now = THEMES[beat];
  const mt = beat === 0 ? 1 : tIn;
  const pill = mixRgb(prev.pill, now.pill, mt);
  const bg = mixRgb(prev.bg, now.bg, mt);
  const bgColor = css(bg);
  const wOf = (k: number) => {
    const th = THEMES[k];
    return measure(WORDS[START_IDX + k], FAM[th.font], th.weight, FS, th.ls);
  };
  const pillW = mix(wOf(Math.max(0, beat - 1)), wOf(beat), mt) + PAD * 2;
  const pillX = 540 - pillW / 2;
  const sy = beat === 0 ? 1 : interpolate(tIn, [0, 0.6, 1], [1.14, 0.96, 1]);
  const sx = beat === 0 ? 1 : interpolate(tIn, [0, 0.6, 1], [0.97, 1.01, 1]);
  const hit = beat === 0 ? 0 : Math.exp(-since / 3.2);
  const listIn = ramp(g, p.enter * 30, 14, EASE.out); // first entrance only (later windows open on the settled list)
  const listPos = START_IDX + step;
  const cam = 1 + 0.02 * Math.sin(g / 70);

  const wordBox: React.CSSProperties = { position: 'absolute', left: 0, width: 1080, top: 0, height: ROW_H, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: FS, lineHeight: 1, whiteSpace: 'nowrap' };

  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, background: bgColor, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse 80% 40% at 50% ${(CY / 1920) * 100}%, ${css(pill, 0.22 + 0.08 * hit)} 0%, ${css(pill, 0.06)} 45%, ${css(pill, 0)} 75%), radial-gradient(ellipse 70% 40% at 15% 0%, rgba(255,255,255,0.07) 0%, rgba(255,255,255,0) 70%)` }} />

      <div style={{ position: 'absolute', inset: 0, transform: `scale(${cam.toFixed(4)})`, transformOrigin: `540px ${CY}px` }}>
        <SpeedBlur vx={0} vy={vy} amount={0.16} max={9}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: CY - ROW_H / 2 - START_IDX * ROW_H, transform: `translateY(${(listY + (1 - listIn) * 40).toFixed(2)}px)` }}>
            {WORDS.map((w, i) => {
              const d = Math.abs(i - listPos);
              const op = Math.max(0, 0.42 - 0.15 * Math.max(0, d - 1)) * listIn;
              const sc = 1 - Math.min(0.14, 0.05 * Math.max(0, d - 0.5));
              const blur = Math.max(0, d - 1.2) * 3.5 + (1 - listIn) * 10;
              return (
                <div key={w} style={{ height: ROW_H, position: 'relative' }}>
                  <span style={{ ...wordBox, fontFamily: INTER, fontWeight: 800, letterSpacing: '-0.035em', color: `rgba(255,255,255,${op.toFixed(3)})`, transform: `scale(${sc.toFixed(4)})`, filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined }}>{w}</span>
                </div>
              );
            })}
          </div>
        </SpeedBlur>

        {/* the lens pill */}
        <div style={{
          position: 'absolute', left: pillX, top: CY - PILL_H / 2, width: pillW, height: PILL_H, transformOrigin: '50% 50%',
          transform: `scale(${(sx * mix(0.6, 1, listIn)).toFixed(4)}, ${sy.toFixed(4)})`, opacity: Math.min(1, listIn * 2.5),
          borderRadius: PILL_H / 2, overflow: 'hidden',
          background: `linear-gradient(180deg, ${css(lighten(pill, 0.16 + 0.07 * hit))} 0%, ${css(lighten(pill, 0.03 * hit))} 50%, ${css(darken(pill, 0.1))} 100%)`,
          boxShadow: ['inset 0 2px 0 rgba(255,255,255,0.5)', 'inset 0 -3px 8px rgba(0,0,0,0.12)', '0 3px 6px rgba(0,0,0,0.35)', `0 30px 90px -20px ${css(pill, 0.5 + 0.25 * hit)}`, `0 0 ${(40 + 60 * hit).toFixed(1)}px ${css(pill, 0.18 + 0.2 * hit)}`].join(', '),
        }}>
          <SpeedBlur vx={0} vy={vy} amount={0.16} max={9}>
            <div style={{ position: 'absolute', left: -pillX, width: 1080, top: PILL_H / 2 - ROW_H / 2 - START_IDX * ROW_H, transform: `translateY(${listY.toFixed(2)}px)` }}>
              {WORDS.map((w, i) => {
                const k = i - START_IDX;
                const th = k >= 0 && k < THEMES.length ? THEMES[k] : THEMES[0];
                return (
                  <div key={w} style={{ height: ROW_H, position: 'relative' }}>
                    <span style={{ ...wordBox, fontFamily: FAM[th.font], fontWeight: th.weight, letterSpacing: `${th.ls}em`, color: th.ink }}>{w}</span>
                  </div>
                );
              })}
            </div>
          </SpeedBlur>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: PILL_H * 0.45, background: 'linear-gradient(rgba(255,255,255,0.18), rgba(255,255,255,0))' }} />
        </div>
      </div>

      {/* feathers synced to the live field colour */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 560, background: `linear-gradient(${bgColor} 52%, ${css(bg, 0)})` }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: CY + 260, height: 420, background: `linear-gradient(${css(bg, 0)}, ${bgColor} 55%)` }} />

      <Chrome right="NUMBER" />
      {/* counter 01/03: same integer beat, rolls one cell in the jump window */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 230, display: 'flex', justifyContent: 'center', alignItems: 'baseline', gap: 22, opacity: listIn }}>
        <span style={{ fontFamily: MONO, fontSize: 30, fontWeight: 700, letterSpacing: '0.18em', color: 'rgba(255,255,255,0.5)' }}>NO.</span>
        <span style={{ display: 'inline-block', height: 120, overflow: 'hidden', fontFamily: HEAD, fontSize: 120, fontWeight: 700, color: css(lighten(pill, 0.1)), lineHeight: '120px' }}>
          <span style={{ display: 'block', transform: `translateY(${(-(beat === 0 ? 0 : beat - 1 + tIn) * 120).toFixed(2)}px)` }}>
            {['–', ...BEATS.map((_, i) => String(i + 1))].map((n) => <span key={n} style={{ display: 'block', height: 120 }}>{n}</span>)}
          </span>
        </span>
        <span style={{ fontFamily: MONO, fontSize: 40, fontWeight: 700, color: 'rgba(255,255,255,0.4)' }}>/ {BEATS.length}</span>
      </div>

      {/* three dots + the item line, integer-beat state */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: listIn }}>
        <div style={{ display: 'flex', gap: 22 }}>
          {BEATS.map((_, i) => i + 1).map((k) => {
            const cur = k === beat;
            const pop = cur ? interpolate(tIn, [0, 0.6, 1], [0.7, 1.15, 1]) : 1;
            return <div key={k} style={{ width: 30, height: 30, borderRadius: 15, background: THEMES[k].pill, opacity: cur ? 1 : k < beat ? 0.55 : 0.22, transform: `scale(${((cur ? 1 : 0.7) * pop).toFixed(3)})`, boxShadow: cur ? `0 0 0 6px ${bgColor}, 0 0 0 8px rgba(255,255,255,0.8), 0 0 26px ${a(THEMES[k].pill, 0.6)}` : 'none' }} />;
          })}
        </div>
        <div style={{ fontFamily: INTER, fontSize: 46, fontWeight: 700, letterSpacing: '-0.02em', color: 'rgba(255,255,255,0.86)', height: 56, position: 'relative', width: 1080, textAlign: 'center' }}>
          {THEMES.map((th, k) => {
            const o = k === beat ? (beat === 0 ? 1 : tIn) : k === beat - 1 ? 1 - tIn : 0;
            return o > 0.01 ? <span key={k} style={{ position: 'absolute', left: 0, right: 0, opacity: o, transform: `translateY(${((k === beat ? 1 - o : -(1 - o)) * 24).toFixed(1)}px)` }}>{th.sub}</span> : null;
          })}
        </div>
      </div>

      <Vignette strength={0.5} inner={0.42} color="#020306" />
      <Grain opacity={0.09} blend="soft-light" />
    </div>
  );
};
