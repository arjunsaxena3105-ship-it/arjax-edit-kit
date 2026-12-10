// Design tokens: mint + ink + white, red only for strikes / the ✗. To re-palette, edit C below AND the literal '#3DDC97' accents in scenes.
// Fonts = the Free setup series (Reel 11): Inter (UI + captions), Space Grotesk (headlines), JetBrains Mono (labels).
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';
import { loadFont as loadSG } from '@remotion/google-fonts/SpaceGrotesk';
import { loadFont as loadJB } from '@remotion/google-fonts/JetBrainsMono';
import data from './data.json';
import edl from './edl.json';

const inter = loadInter('normal', { weights: ['400', '500', '600', '700', '800', '900'], subsets: ['latin', 'latin-ext'] });
const sg = loadSG('normal', { weights: ['300', '500', '600', '700'], subsets: ['latin', 'latin-ext'] });
const jb = loadJB('normal', { weights: ['500', '700', '800'], subsets: ['latin', 'latin-ext'] });

export const INTER = `${inter.fontFamily}, Arial, sans-serif`;
export const HEAD = `${sg.fontFamily}, ${inter.fontFamily}, Arial, sans-serif`; // ₹ falls back to Inter
export const MONO = `${jb.fontFamily}, Consolas, monospace`;

export const C = {
  ink: '#06100C',
  ink2: '#0A1712',
  surface: '#0F2019',
  surface2: '#132A21',
  line: 'rgba(185,245,216,0.14)',
  mint: '#3DDC97',
  mintD: '#1FAF72',
  mintL: '#B9F5D8',
  white: '#F2FBF6',
  muted: 'rgba(242,251,246,0.62)',
  dim: 'rgba(242,251,246,0.38)',
  red: '#FF5A5A',
  // light card (countdown) = paper + ink + deep mint
  paper: '#F2F6F1',
  paperInk: '#0A1A12',
  paperAccent: '#12A26A',
};

export const FPS = 30;
export const D = data as unknown as {
  total: number;
  env: number[];
  caps: { t0: number; t1: number; words: { t: number; w: string; hi: boolean }[] }[];
};
// the MG edit list (layout + scenes + all text and times)
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const E = edl as any;
export const TOTAL_FRAMES = Math.ceil(D.total * FPS);

// real voice envelope (recorder voice only, no SFX) at a fractional frame, linear interp
export const envAt = (frame: number) => {
  if (frame < 0) return 0;
  const i = Math.floor(frame);
  const a = D.env[i] ?? 0;
  const b = D.env[i + 1] ?? a;
  return a + (b - a) * (frame - i);
};

export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const hexRgb = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const a = (hex: string, al: number) => `rgba(${hexRgb(hex).join(',')},${al})`;
export const mixHex = (x: string, y: string, t: number) => {
  const p = hexRgb(x), q = hexRgb(y), k = clamp01(t);
  return `rgb(${p.map((v, i) => Math.round(v + (q[i] - v) * k)).join(',')})`;
};
