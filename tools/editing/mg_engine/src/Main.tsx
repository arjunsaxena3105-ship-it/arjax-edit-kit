// MG engine composite: the raw cut (face + its own audio mix) + MG panel + seam captions + optional money-notes overlay.
// Everything it shows comes from src/edl.json (layout, scenes, text, times) and src/data.json (captions + voice envelope, from prep.py).
import React from 'react';
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { EASE, ramp } from './fx/Polish';
import { layoutAt, panelH, capY, FACE_SHIFT } from './layout';
import { PanelBg, SP } from './common';
import { Captions } from './Captions';
import { Hook } from './scenes/Hook';
import { ListBeat } from './scenes/ListBeat';
import { Slides } from './scenes/Slides';
import { Artifact } from './scenes/Artifact';
import { Countdown } from './scenes/Countdown';
import { ProjectDoc } from './scenes/ProjectDoc';
import { Pricing } from './scenes/Pricing';
import { VoiceCTA } from './scenes/VoiceCTA';
import { Share } from './scenes/Share';
import { Notes } from './scenes/Notes';
import { E } from './theme';

const KINDS: Record<string, React.FC<SP>> = {
  hook: Hook, list: ListBeat, slides: Slides, app: Artifact, dial: Countdown, doc: ProjectDoc,
  table: Pricing, voice: VoiceCTA, share: Share,
};
type Scene = { id: string; t0: number; t1: number; C: React.FC<SP>; p: Record<string, unknown> };
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const SCENES: Scene[] = (E.scenes as any[]).map((s, i) => {
  const C = KINDS[s.type];
  if (!C) throw new Error(`edl.json scene ${i}: unknown type "${s.type}" (use ${Object.keys(KINDS).join(', ')})`);
  const p = s.type === 'list' ? { ...E.lists[s.list], ...s } : s;
  return { id: `${s.type}${i}`, t0: s.t0, t1: s.t1, C, p };
});
const XF = 7; // scene crossfade frames (blur-slide style: opacity + blur + small rise)

export const Main: React.FC = () => {
  const g = useCurrentFrame();
  const t = g / 30;
  const { p, k } = layoutAt(t);
  const H = panelH(k);
  const panelY = -(1 - p) * H;
  const shift = FACE_SHIFT * p;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <AbsoluteFill style={{ transform: `translateY(${shift.toFixed(2)}px)` }}>
        <OffthreadVideo src={staticFile(E.video ?? 'raw.mp4')} />
      </AbsoluteFill>

      {p > 0.001 && (
        <>
          {/* soft shadow the panel casts on the face */}
          <div style={{ position: 'absolute', left: 0, right: 0, top: panelY + H, height: 90, background: 'linear-gradient(rgba(0,0,0,0.45), rgba(0,0,0,0))' }} />
          <div style={{ position: 'absolute', left: 0, top: panelY, width: 1080, height: H, overflow: 'hidden' }}>
            <PanelBg H={H} />
            {SCENES.map((s) => {
              const hasPrev = SCENES.some((o) => Math.abs(o.t1 - s.t0) < 0.01);
              const hasNext = SCENES.some((o) => Math.abs(o.t0 - s.t1) < 0.01);
              const from = Math.round(s.t0 * 30);
              const until = Math.round(s.t1 * 30) + (hasNext ? XF : 0);
              if (g < from || g >= until) return null;
              const f = g - from;
              const inP = hasPrev ? ramp(f, 0, XF, EASE.out) : 1;
              const outP = hasNext ? 1 - ramp(g - Math.round(s.t1 * 30), 0, XF, EASE.exit) : 1;
              const o = inP * outP;
              const blur = (1 - inP) * 12 + (1 - outP) * 10;
              return (
                <Sequence key={s.id} from={from} durationInFrames={until - from} layout="none">
                  <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: H, opacity: o, filter: blur > 0.3 ? `blur(${blur.toFixed(2)}px)` : undefined, transform: `translateY(${((1 - inP) * 24 - (1 - outP) * 16).toFixed(1)}px)` }}>
                    <s.C f={f} t0={s.t0} k={k} H={H} p={s.p} />
                  </div>
                </Sequence>
              );
            })}
          </div>
        </>
      )}

      {E.notes && <Notes />}
      <Captions y={capY(k)} />
    </AbsoluteFill>
  );
};
