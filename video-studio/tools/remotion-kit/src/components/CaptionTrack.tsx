import {useMemo} from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {createTikTokStyleCaptions, type Caption} from '@remotion/captions';
import {spr} from '../lib/tokens';
import {alpha, isLight, useTheme} from '../lib/theme';
import {useUnit} from '../lib/useUnit';

/**
 * Word-level captions from a Caption[] JSON (startMs/endMs per word, text carries the leading space).
 * Pages are grouped by createTikTokStyleCaptions; the ACTIVE word is highlighted via fixed-size colour change
 * (no per-glyph split, no layout shift). RTL supported: set rtl and Arabic words render in logical order.
 * A page never spans a sentence end (. ! ? ؟ … ؛) or a pause >= breakMs (T: POC page «عشر ثوان. بعد»).
 */
const SENTENCE_END = /[.!?؟…؛]["»”')]*\s*$/;

/** Split words into sentences, then page each sentence on its own, so one page never holds the end of one
 * sentence and the start of the next. Pure: exported for tests. */
export const paginateCaptions = (captions: Caption[], groupMs = 1400, breakMs = 350) => {
  const sentences: Caption[][] = [];
  let cur: Caption[] = [];
  for (const c of captions) {
    cur.push(c);
    if (SENTENCE_END.test(c.text)) {
      sentences.push(cur);
      cur = [];
    }
  }
  if (cur.length) sentences.push(cur);
  const pages = sentences.flatMap((s) => {
    const first = s[0];
    // the library only starts a page on a token with a leading space: normalise the first token
    const norm = [{...first, text: ' ' + first.text.trimStart()}, ...s.slice(1)];
    const ps = createTikTokStyleCaptions({captions: norm, combineTokensWithinMilliseconds: groupMs, breakOnSilenceAfterMilliseconds: breakMs}).pages;
    // no orphan: a one-word last page of a sentence joins the page before it (unless a real pause split them)
    const lastP = ps[ps.length - 1];
    const prevP = ps[ps.length - 2];
    if (prevP && lastP.tokens.length === 1 && lastP.startMs - prevP.tokens[prevP.tokens.length - 1].toMs < breakMs) {
      ps.splice(ps.length - 2, 2, {...prevP, text: prevP.text + ' ' + lastP.text.trimStart(), tokens: [...prevP.tokens, {...lastP.tokens[0], text: ' ' + lastP.tokens[0].text.trimStart()}]});
    }
    return ps;
  });
  // durationMs from the library is "until the next page of the same sentence" (Infinity for the last one)
  return pages.map((p, i) => {
    const last = p.tokens[p.tokens.length - 1];
    const next = pages[i + 1]?.startMs ?? Infinity;
    return {...p, durationMs: Math.min(next, last ? last.toMs : p.startMs + p.durationMs) - p.startMs};
  });
};

export const CaptionTrack: React.FC<{captions: Caption[]; rtl?: boolean; groupMs?: number}> = ({captions, rtl = false, groupMs = 1400}) => {
  const {fps} = useVideoConfig();
  const pages = useMemo(() => paginateCaptions(captions, groupMs), [captions, groupMs]);
  return (
    <>
      {pages.map((page, i) => {
        const nextStart = pages[i + 1]?.startMs ?? Infinity;
        const endMs = Math.min(nextStart, page.startMs + page.durationMs + 250);
        const from = Math.round((page.startMs / 1000) * fps);
        const d = Math.max(2, Math.round(((endMs - page.startMs) / 1000) * fps));
        return (
          <Sequence key={i} from={from} durationInFrames={d} layout="none">
            <Page page={page} rtl={rtl} />
          </Sequence>
        );
      })}
    </>
  );
};

const Page: React.FC<{page: ReturnType<typeof createTikTokStyleCaptions>['pages'][number]; rtl: boolean}> = ({page, rtl}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {u, portrait} = useUnit();
  const nowMs = page.startMs + (frame / fps) * 1000;
  const pop = spring({frame, fps, config: spr.pop});
  const {color, font} = useTheme();
  const light = isLight(color.bg);
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: (portrait ? 490 : 78) * u /* 9:16 text box ends at y=1440 (14§4.5, C-14-018); Reels UI covers the bottom 420 px */, pointerEvents: 'none'}}>
      <div dir={rtl ? 'rtl' : 'ltr'} lang={rtl ? 'ar' : 'en'} style={{
        transform: `translateY(${(1 - pop) * 18 * u}px) scale(${interpolate(pop, [0, 1], [0.94, 1])})`,
        opacity: interpolate(frame, [0, 4], [0, 1], {extrapolateRight: 'clamp'}),
        fontFamily: rtl ? font.arabic : font.latin, fontWeight: 700, fontSize: 64 * u, lineHeight: 1.4,
        letterSpacing: rtl ? 0 : '-0.01em', textAlign: 'center', whiteSpace: 'pre', maxWidth: (portrait ? 920 : 1500) * u,
        padding: `${6 * u}px ${34 * u}px`, borderRadius: 30 * u,
        background: alpha(color.surface, light ? 0.92 : 0.55), boxShadow: `0 ${10 * u}px ${50 * u}px rgba(0,0,0,${light ? 0.12 : 0.45})`,
      }}>
        {page.tokens.map((t) => {
          const active = t.fromMs <= nowMs && t.toMs > nowMs;
          const past = t.toMs <= nowMs;
          return (
            <span key={t.fromMs} style={{
              display: 'inline-block', whiteSpace: 'pre',
              color: active ? color.highlight : past ? color.ink : alpha(color.ink, 0.55),
              textShadow: light ? 'none' : active ? `0 0 ${24 * u}px ${alpha(color.highlight, 0.45)}` : '0 2px 10px rgba(0,0,0,.6)',
            }}>{t.text}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
