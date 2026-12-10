/**
 * G2 style frames: three identity directions for the same hook, at 1080x1920.
 * Each direction derives from the IDEA (film editing / shot length), not from a template:
 *   A  غرفة المونتاج  — film lab: celluloid strip, splice marks, tungsten amber, heavy grain
 *   B  صحيفة البيانات — editorial data: paper, ink, one red, Naskh headline, bars to scale
 *   C  خط الزمن       — NLE timeline: the data IS the picture (clip lengths to scale, 1935 vs 2005)
 * Palettes follow 60-30-10; Arabic is never letter-spaced; text stays inside the 9:16 box (y <= 1440).
 */
import React from 'react';
import {AbsoluteFill} from 'remotion';
import '../lib/fonts';
import {GrainOverlay} from '../components/GrainOverlay';

const HOOK1 = 'كل 4 ثوانٍ…';
const HOOK2 = 'قَطع';
const CAPTION = ['أفلامك', 'المفضلة', 'تقطع', 'اللقطة'];
const ACTIVE = 2;

const ar = (f: string) => `"${f}", "IBM Plex Sans Arabic", sans-serif`;
const MONO = '"JetBrains Mono", monospace';

const Caption: React.FC<{ink: string; dim: string; active: string; box: string; font: string; underline?: boolean}> = ({ink, dim, active, box, font, underline}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: 1330, display: 'flex', justifyContent: 'center'}}>
    <div dir="rtl" lang="ar" style={{fontFamily: font, fontWeight: 700, fontSize: 58, lineHeight: 1.5, padding: '4px 30px',
      background: box, borderRadius: 14, display: 'flex', gap: 16}}>
      {CAPTION.map((w, i) => (
        <span key={i} style={{color: i === ACTIVE ? active : i < ACTIVE ? ink : dim,
          borderBottom: underline && i === ACTIVE ? `6px solid ${active}` : undefined}}>{w}</span>
      ))}
    </div>
  </div>
);

/* ───────────── A · Film lab ───────────── */
const A = {bg: '#0C0906', base: '#5A2E14', amber: '#E9A23B', paper: '#F3E9D8', red: '#D63B25', mute: '#B5A28A'};

const FilmStrip: React.FC = () => {
  const frames = [
    'linear-gradient(160deg,#f2c27a 0%,#a0522d 55%,#2a140a 100%)',
    'linear-gradient(200deg,#3c6e71 0%,#1d2b2c 60%,#0c0906 100%)',
    'radial-gradient(circle at 30% 40%,#ffe2a8 0%,#c76b2a 35%,#2b1408 80%)',
    'linear-gradient(180deg,#6b3a1e 0%,#e9a23b 50%,#3a1f10 100%)',
    'linear-gradient(140deg,#1d2b2c 0%,#56777a 45%,#0c0906 100%)',
    'radial-gradient(circle at 70% 60%,#f3e9d8 0%,#b5743a 30%,#1a0d06 75%)',
    'linear-gradient(170deg,#f2c27a 0%,#7a3b1c 60%,#120a05 100%)',
  ];
  return (
    <div style={{position: 'absolute', left: 70, top: -160, width: 300, height: 2300, transform: 'rotate(4deg)',
      background: `linear-gradient(90deg, ${A.base}ee, #7a3f1cdd 50%, ${A.base}ee)`, boxShadow: '0 0 80px rgba(233,162,59,.18)'}}>
      {/* sprocket holes */}
      {[16, 254].map((x) => Array.from({length: 36}).map((_, i) => (
        <div key={`${x}-${i}`} style={{position: 'absolute', left: x, top: 20 + i * 64, width: 30, height: 40, borderRadius: 7, background: A.bg}} />
      )))}
      {/* frames + splice marks */}
      {frames.map((bg, i) => (
        <React.Fragment key={i}>
          <div style={{position: 'absolute', left: 62, top: 120 + i * 300, width: 176, height: 250, background: bg,
            boxShadow: 'inset 0 0 30px rgba(0,0,0,.55)', filter: 'saturate(.85) contrast(1.05)'}} />
          <div style={{position: 'absolute', left: 50, top: 120 + i * 300 + 262, width: 200, height: 4, background: A.red, opacity: 0.9, transform: 'rotate(-2deg)'}} />
          <div style={{position: 'absolute', left: 250, top: 120 + i * 300 + 236, fontFamily: MONO, fontSize: 15, color: A.amber, opacity: 0.8,
            writingMode: 'vertical-rl'}}>{`00:00:${String(4 * (i + 1)).padStart(2, '0')}:00`}</div>
        </React.Fragment>
      ))}
    </div>
  );
};

export const StyleFrameA: React.FC = () => (
  <AbsoluteFill style={{background: A.bg, overflow: 'hidden'}}>
    <AbsoluteFill style={{background: `radial-gradient(900px 700px at 85% 18%, ${A.amber}38, transparent 70%)`}} />
    <AbsoluteFill style={{background: `radial-gradient(500px 900px at -5% 30%, ${A.red}40, transparent 70%)`, mixBlendMode: 'screen'}} />
    <FilmStrip />
    <div style={{position: 'absolute', right: 80, top: 520, width: 560, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 18}}>
      <div style={{fontFamily: MONO, fontSize: 28, color: A.amber, letterSpacing: '0.08em'}}>TC 00:00:04:00 ▸ CUT</div>
      <div dir="rtl" lang="ar" style={{fontFamily: ar('Reem Kufi'), fontWeight: 700, fontSize: 128, lineHeight: 1.25, color: A.paper, textAlign: 'right'}}>{HOOK1}</div>
      <div dir="rtl" lang="ar" style={{fontFamily: ar('Reem Kufi'), fontWeight: 700, fontSize: 230, lineHeight: 1.1, color: A.amber,
        textShadow: `0 0 18px ${A.amber}aa, 0 0 70px ${A.red}88`}}>{HOOK2}</div>
      <div dir="rtl" lang="ar" style={{fontFamily: ar('IBM Plex Sans Arabic'), fontWeight: 500, fontSize: 44, color: A.mute, marginTop: 10}}>ولم تلاحظ</div>
    </div>
    <Caption ink={A.paper} dim="#8a7a66" active={A.amber} box="rgba(12,9,6,.72)" font={ar('IBM Plex Sans Arabic')} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 55% 45%, transparent 45%, rgba(0,0,0,.72) 100%)'}} />
    <GrainOverlay opacity={0.16} frequency={0.9} />
  </AbsoluteFill>
);

/* ───────────── B · Editorial data ───────────── */
const B = {paper: '#F1EBE0', ink: '#15130F', red: '#E2331F', mute: '#6A6257', rule: '#15130F'};

const Bar: React.FC<{label: string; value: string; w: number; color: string; y: number}> = ({label, value, w, color, y}) => (
  <div style={{position: 'absolute', right: 90, top: y, width: 900}}>
    <div dir="rtl" style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontFamily: ar('IBM Plex Sans Arabic'), fontWeight: 700, fontSize: 40, color: B.ink}}>
      <span>{label}</span>
      {/* comparison in WORDS, not '<'/'≈': symbols inside RTL runs read backwards or mirror (bidi) */}
      <span style={{color, fontWeight: 700}}>{value}</span>
    </div>
    <div style={{marginTop: 14, height: 54, width: w, marginLeft: 'auto', background: color}} />
  </div>
);

export const StyleFrameB: React.FC = () => (
  <AbsoluteFill style={{background: B.paper, overflow: 'hidden'}}>
    {/* halftone corner */}
    <AbsoluteFill style={{backgroundImage: `radial-gradient(${B.ink} 1.6px, transparent 1.8px)`, backgroundSize: '14px 14px',
      WebkitMaskImage: 'radial-gradient(circle at 0% 100%, black 0%, transparent 42%)', opacity: 0.18}} />
    {/* masthead */}
    <div style={{position: 'absolute', left: 90, right: 90, top: 240, borderTop: `6px solid ${B.rule}`, borderBottom: `1.5px solid ${B.rule}`, height: 12}} />
    <div style={{position: 'absolute', left: 90, right: 90, top: 272, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
      <span style={{fontFamily: '"Inter", sans-serif', fontWeight: 500, fontSize: 24, color: B.mute}}>Cutting et al. · i-Perception 2011</span>
      <span dir="rtl" style={{fontFamily: ar('IBM Plex Sans Arabic'), fontWeight: 700, fontSize: 28, color: B.red}}>تحقيق بالأرقام · 01</span>
    </div>
    <div dir="rtl" lang="ar" style={{position: 'absolute', right: 90, top: 360, textAlign: 'right'}}>
      <div style={{fontFamily: ar('Amiri'), fontWeight: 700, fontSize: 150, lineHeight: 1.35, color: B.ink}}>{HOOK1}</div>
      <div style={{fontFamily: ar('Amiri'), fontWeight: 700, fontSize: 210, lineHeight: 1.15, color: B.red}}>{HOOK2}.</div>
    </div>
    <div style={{position: 'absolute', left: 90, right: 90, top: 860, borderTop: `1.5px solid ${B.rule}`}} />
    <div dir="rtl" style={{position: 'absolute', right: 90, top: 890, fontFamily: ar('IBM Plex Sans Arabic'), fontWeight: 500, fontSize: 30, color: B.mute}}>
      متوسط طول اللقطة في 160 فيلمًا من هوليوود
    </div>
    <Bar label="الثلاثينيات" value="نحو 10 ثوانٍ" w={900} color={B.ink} y={960} />
    <Bar label="بعد 2000" value="أقل من 4" w={360} color={B.red} y={1110} />
    <Caption ink={B.ink} dim="#9b9284" active={B.red} box="transparent" font={ar('IBM Plex Sans Arabic')} underline />
    <GrainOverlay opacity={0.07} frequency={0.95} blend="multiply" />
  </AbsoluteFill>
);

/* ───────────── C · NLE timeline ───────────── */
const C = {bg: '#121417', panel: '#1A1E23', line: '#272C33', text: '#EDEFF2', mute: '#6E7782', clipA: '#2BA89A', clipB: '#D9654B', head: '#F5C04A'};
const PX_PER_S = 22;                                    // 40 s visible across ~880 px
const OLD = [10, 10, 10, 10];                           // 1930s: ~10 s shots
const NEW = [2.1, 4.8, 1.6, 3.9, 2.7, 5.2, 1.9, 3.3, 2.4, 4.1, 1.7, 3.0, 2.6, 0.9]; // illustrative, mean ≈ 2.9 s (<4)

const Track: React.FC<{y: number; label: string; clips: number[]; color: string}> = ({y, label, clips, color}) => {
  let x = 0;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 120}}>
      <div style={{position: 'absolute', left: 40, top: 0, width: 110, height: 120, background: C.panel, borderRadius: 8,
        display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', gap: 4}}>
        <span style={{fontFamily: MONO, fontSize: 22, color: C.mute}}>V1</span>
        <span style={{fontFamily: MONO, fontWeight: 700, fontSize: 30, color: C.text}}>{label}</span>
      </div>
      {clips.map((d, i) => {
        const left = 160 + x * PX_PER_S; x += d;
        return (
          <div key={i} style={{position: 'absolute', left, top: 0, width: d * PX_PER_S - 4, height: 120, borderRadius: 6,
            background: `linear-gradient(180deg, ${color}, ${color}cc)`, boxShadow: `inset 0 0 0 2px ${color}`, overflow: 'hidden'}}>
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 46, background: 'repeating-linear-gradient(90deg, rgba(0,0,0,.18) 0 38px, rgba(255,255,255,.06) 38px 40px)'}} />
          </div>
        );
      })}
    </div>
  );
};

export const StyleFrameC: React.FC = () => (
  <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
    <AbsoluteFill style={{background: `radial-gradient(1000px 700px at 80% 20%, ${C.head}14, transparent 70%)`}} />
    {/* app bar */}
    <div style={{position: 'absolute', left: 40, right: 40, top: 230, display: 'flex', justifyContent: 'space-between', fontFamily: MONO, fontSize: 24, color: C.mute}}>
      <span>SEQ_01 · 30 fps</span><span style={{color: C.head}}>● REC 00:00:04:00</span>
    </div>
    <div dir="rtl" lang="ar" style={{position: 'absolute', right: 80, top: 330, textAlign: 'right'}}>
      <div style={{fontFamily: ar('Alexandria'), fontWeight: 800, fontSize: 124, lineHeight: 1.3, color: C.text}}>{HOOK1}</div>
      <div style={{fontFamily: ar('Alexandria'), fontWeight: 800, fontSize: 200, lineHeight: 1.15, color: C.head}}>{HOOK2}</div>
      <div style={{fontFamily: ar('IBM Plex Sans Arabic'), fontWeight: 500, fontSize: 40, color: C.mute, marginTop: 6}}>ولم تلاحظ</div>
    </div>
    {/* timeline panel */}
    <div style={{position: 'absolute', left: 20, right: 20, top: 860, height: 420, background: '#0E1013', borderRadius: 18, border: `1px solid ${C.line}`}} />
    {/* ruler */}
    {Array.from({length: 41}).map((_, s) => (
      <div key={s} style={{position: 'absolute', left: 160 + s * PX_PER_S, top: 890, width: 1.5, height: s % 5 === 0 ? 26 : 12, background: s % 5 === 0 ? C.mute : C.line}} />
    ))}
    {[0, 10, 20, 30].map((s) => (
      <div key={s} style={{position: 'absolute', left: 160 + s * PX_PER_S + 6, top: 918, fontFamily: MONO, fontSize: 18, color: C.mute}}>{`${s}s`}</div>
    ))}
    <Track y={960} label="1935" clips={OLD} color={C.clipA} />
    <Track y={1110} label="2005" clips={NEW} color={C.clipB} />
    {/* playhead at 4 s */}
    <div style={{position: 'absolute', left: 160 + 4 * PX_PER_S - 1, top: 884, width: 3, height: 370, background: C.head, boxShadow: `0 0 18px ${C.head}`}} />
    <div style={{position: 'absolute', left: 160 + 4 * PX_PER_S - 13, top: 872, width: 0, height: 0, borderLeft: '14px solid transparent', borderRight: '14px solid transparent', borderTop: `18px solid ${C.head}`}} />
    <Caption ink={C.text} dim="#5d6670" active={C.head} box="rgba(18,20,23,.85)" font={ar('IBM Plex Sans Arabic')} />
    <GrainOverlay opacity={0.05} frequency={0.9} />
  </AbsoluteFill>
);
