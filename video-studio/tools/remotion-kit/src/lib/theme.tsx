/**
 * Theme = the project's visual identity, chosen at G2 and passed in the spec (`spec.theme`).
 * Components read ROLES (bg, ink, primary, highlight…), never hue names, so one kit can wear any identity.
 *
 * Rule (studio-director, G2): never ship the kit's default look. The fallback preset is `draft`: a
 * deliberately neutral grey with one muted accent that looks unfinished on purpose. A render that still
 * shows `draft` has skipped G2.
 */
import {createContext, useContext} from 'react';
import {z} from 'zod';

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, 'colour must be #RRGGBB');

export const ColorRoles = z.object({
  bg: hex,          // 60%: the field
  surface: hex,     // cards, caption plates
  ink: hex,         // primary text
  mute: hex,        // secondary text, rules
  primary: hex,     // 30%: brand colour
  secondary: hex,   // supporting colour
  accent: hex,      // 10%: the one thing the eye must find
  highlight: hex,   // active caption word, counters
});
export type Colors = z.infer<typeof ColorRoles>;

export const ThemeSchema = z.object({
  preset: z.enum(['draft', 'neon', 'filmlab', 'editorial', 'timeline']).default('draft'),
  color: ColorRoles.partial().default({}),
  font: z.object({arabic: z.string(), latin: z.string(), mono: z.string()}).partial().default({}),
  grade: z.object({
    grainOpacity: z.number().min(0).max(0.3), grainFrequency: z.number(),
    vignette: z.number().min(0).max(1),
  }).partial().default({}),
  /** gradient fill on accent title words; off for flat/editorial identities */
  accentGradient: z.boolean().optional(),
  /** coloured glow strength under titles (0 = none) */
  glow: z.number().min(0).max(1).optional(),
  /** light leaks on transitions (a film-look device, wrong for flat UI identities) */
  lightLeaks: z.boolean().optional(),
});
export type ThemeInput = z.input<typeof ThemeSchema>;

export type Theme = {
  name: string;
  color: Colors;
  font: {arabic: string; latin: string; mono: string};
  grade: {grainOpacity: number; grainFrequency: number; vignette: number};
  accentGradient: boolean;
  glow: number;
  lightLeaks: boolean;
};

const PLEX = '"IBM Plex Sans Arabic", "Noto Sans Arabic", sans-serif';
const INTER = '"Inter", "IBM Plex Sans Arabic", sans-serif';
const MONO = '"JetBrains Mono", ui-monospace, monospace';

export const PRESETS: Record<z.infer<typeof ThemeSchema>['preset'], Theme> = {
  draft: {
    name: 'draft', accentGradient: false, glow: 0, lightLeaks: false,
    color: {bg: '#1c1c1c', surface: '#2a2a2a', ink: '#ececec', mute: '#8c8c8c',
      primary: '#5f6b73', secondary: '#45494c', accent: '#b0a48a', highlight: '#d8cfb8'},
    font: {arabic: PLEX, latin: INTER, mono: MONO},
    grade: {grainOpacity: 0, grainFrequency: 0.85, vignette: 0.2},
  },
  // the kit's original look, kept only for old specs: saturated violet/pink/cyan on near-black
  neon: {
    name: 'neon', accentGradient: true, glow: 0.38, lightLeaks: true,
    color: {bg: '#07060d', surface: '#120e24', ink: '#f6f4ff', mute: '#a29fc2',
      primary: '#7c5cff', secondary: '#ff4d8d', accent: '#33d1ff', highlight: '#ffb84d'},
    font: {arabic: PLEX, latin: INTER, mono: MONO},
    grade: {grainOpacity: 0.09, grainFrequency: 0.85, vignette: 0.55},
  },
  // style frame A: warm film-lab, tungsten amber on burnt umber, one red
  filmlab: {
    name: 'filmlab', accentGradient: false, glow: 0.25, lightLeaks: true,
    color: {bg: '#0C0906', surface: '#1f140c', ink: '#F3E9D8', mute: '#B5A28A',
      primary: '#5A2E14', secondary: '#3c6e71', accent: '#D63B25', highlight: '#E9A23B'},
    font: {arabic: PLEX, latin: INTER, mono: MONO},
    grade: {grainOpacity: 0.11, grainFrequency: 0.8, vignette: 0.5},
  },
  // style frame B: editorial print, ink on paper, one red, no glow, no leaks
  editorial: {
    name: 'editorial', accentGradient: false, glow: 0, lightLeaks: false,
    color: {bg: '#F1EBE0', surface: '#E6DED0', ink: '#15130F', mute: '#6A6257',
      primary: '#15130F', secondary: '#6A6257', accent: '#E2331F', highlight: '#E2331F'},
    font: {arabic: PLEX, latin: INTER, mono: MONO},
    grade: {grainOpacity: 0.05, grainFrequency: 0.9, vignette: 0.08},
  },
  // style frame C: NLE timeline UI, graphite with teal/coral clips and a yellow playhead
  timeline: {
    name: 'timeline', accentGradient: false, glow: 0, lightLeaks: false,
    color: {bg: '#121417', surface: '#1A1E23', ink: '#EDEFF2', mute: '#6E7782',
      primary: '#2BA89A', secondary: '#D9654B', accent: '#F5C04A', highlight: '#F5C04A'},
    font: {arabic: PLEX, latin: INTER, mono: MONO},
    grade: {grainOpacity: 0.03, grainFrequency: 0.9, vignette: 0.25},
  },
};

/** Preset + overrides -> a complete Theme. Accepts undefined (-> draft). */
export const resolveTheme = (input?: ThemeInput): Theme => {
  const t = ThemeSchema.parse(input ?? {});
  const p = PRESETS[t.preset];
  return {
    name: t.preset,
    color: {...p.color, ...t.color},
    font: {...p.font, ...t.font},
    grade: {...p.grade, ...t.grade},
    accentGradient: t.accentGradient ?? p.accentGradient,
    glow: t.glow ?? p.glow,
    lightLeaks: t.lightLeaks ?? p.lightLeaks,
  };
};

/** '#rrggbb' + alpha 0..1 -> 'rgba(r,g,b,a)' */
export const alpha = (c: string, a: number) => {
  const n = parseInt(c.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
};

/** Relative luminance (WCAG) for choosing scrims/shadows that suit light vs dark identities. */
export const luminance = (c: string) => {
  const n = parseInt(c.slice(1), 16);
  const ch = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
};
export const isLight = (c: string) => luminance(c) > 0.4;

const ThemeContext = createContext<Theme>(PRESETS.draft);
export const ThemeProvider: React.FC<{theme: Theme; children: React.ReactNode}> = ({theme, children}) => (
  <ThemeContext.Provider value={theme}>{children}</ThemeContext.Provider>
);
export const useTheme = () => useContext(ThemeContext);

/** Linear mix of two '#rrggbb' colours in sRGB (t=0 -> a, t=1 -> b). Enough for depth layers and tints. */
export const mix = (a: string, b: string, t: number) => {
  const pa = parseInt(a.slice(1), 16), pb = parseInt(b.slice(1), 16);
  const ch = (s: number) => Math.round((((pa >> s) & 255) * (1 - t)) + (((pb >> s) & 255) * t));
  return '#' + [16, 8, 0].map((s) => ch(s).toString(16).padStart(2, '0')).join('');
};
