// Layout timeline (out-time seconds). face = untouched face video; split = MG panel on top (0..960), face shifted
// into the bottom half, caption pill riding the seam; full = MG covers the whole frame (used over the right-glances).
// Every change eases over TR seconds (swift in-out), so the panel slides / extends instead of cutting.
import { EASE } from './fx/Polish';
import { clamp01, E } from './theme';

export type Mode = 'face' | 'split' | 'full';
export const LAY: [number, Mode][] = E.layout;
export const TR = 0.3;
export const FACE_SHIFT: number = E.faceShift ?? 640; // px the face moves down in split (head lands just under the seam)

const val = (m: Mode) => ({ p: m === 'face' ? 0 : 1, k: m === 'full' ? 1 : 0 });

export const layoutAt = (t: number) => {
  let { p, k } = val(LAY[0][1]);
  for (let i = 1; i < LAY.length; i++) {
    const [b, m] = LAY[i];
    if (t < b) break;
    const u = EASE.swift(clamp01((t - b) / TR));
    const v = val(m);
    p += (v.p - p) * u;
    k += (v.k - k) * u;
  }
  return { p, k };
};

// panel geometry for a layout state
export const panelH = (k: number) => 960 + 960 * k;
export const capY = (k: number) => 960 + 520 * k; // caption centre: on the seam, or the lower third over full-screen MG
