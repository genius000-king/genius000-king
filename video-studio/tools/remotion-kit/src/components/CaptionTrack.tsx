import {useMemo} from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {createTikTokStyleCaptions, type Caption} from '@remotion/captions';
import {color, font, spr} from '../lib/tokens';
import {useUnit} from '../lib/useUnit';

/**
 * Word-level captions from a Caption[] JSON (startMs/endMs per word, text carries the leading space).
 * Pages are grouped by createTikTokStyleCaptions; the ACTIVE word is highlighted via fixed-size colour change
 * (no per-glyph split, no layout shift). RTL supported: set rtl and Arabic words render in logical order.
 */
export const CaptionTrack: React.FC<{captions: Caption[]; rtl?: boolean; groupMs?: number}> = ({captions, rtl = false, groupMs = 1400}) => {
  const {fps} = useVideoConfig();
  const {pages} = useMemo(() => createTikTokStyleCaptions({captions, combineTokensWithinMilliseconds: groupMs}), [captions, groupMs]);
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
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: (portrait ? 490 : 78) * u /* 9:16 text box ends at y=1440 (14§4.5, C-14-018); Reels UI covers the bottom 420 px */, pointerEvents: 'none'}}>
      <div dir={rtl ? 'rtl' : 'ltr'} lang={rtl ? 'ar' : 'en'} style={{
        transform: `translateY(${(1 - pop) * 18 * u}px) scale(${interpolate(pop, [0, 1], [0.94, 1])})`,
        opacity: interpolate(frame, [0, 4], [0, 1], {extrapolateRight: 'clamp'}),
        fontFamily: rtl ? font.arabic : font.latin, fontWeight: 700, fontSize: 64 * u, lineHeight: 1.4,
        letterSpacing: rtl ? 0 : '-0.01em', textAlign: 'center', whiteSpace: 'pre', maxWidth: (portrait ? 920 : 1500) * u,
        padding: `${6 * u}px ${34 * u}px`, borderRadius: 30 * u,
        background: 'rgba(8,6,18,.42)', boxShadow: `0 ${10 * u}px ${50 * u}px rgba(0,0,0,.45), inset 0 1px 0 rgba(255,255,255,.08)`,
      }}>
        {page.tokens.map((t) => {
          const active = t.fromMs <= nowMs && t.toMs > nowMs;
          const past = t.toMs <= nowMs;
          return (
            <span key={t.fromMs} style={{
              display: 'inline-block', whiteSpace: 'pre',
              color: active ? color.amber : past ? color.ink : 'rgba(246,244,255,.55)',
              textShadow: active ? `0 0 ${24 * u}px rgba(255,184,77,.55)` : '0 2px 10px rgba(0,0,0,.6)',
            }}>{t.text}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
