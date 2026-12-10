import {z} from 'zod';
import {ThemeSchema} from './theme';

export const SceneSchema = z.object({
  id: z.string(),
  type: z.enum(['title', 'parallax', 'counter']),
  seconds: z.number().positive(),
  transitionOut: z.enum(['cut', 'zoomThrough', 'pushBlur', 'circleReveal']).default('cut'),
  title: z.string().optional(),
  subtitle: z.string().optional(),
  kicker: z.string().optional(),
  counter: z.object({to: z.number(), from: z.number().default(0), label: z.string(), suffix: z.string().default('')}).optional(),
  lowerThird: z.object({name: z.string(), role: z.string()}).optional(),
});

export const SpecSchema = z.object({
  rtl: z.boolean().default(true),
  /** identity chosen at G2: {preset, color?, font?, grade?}. Missing -> 'draft' (grey, on purpose). */
  theme: ThemeSchema.optional(),
  transitionFrames: z.number().default(12),
  captions: z.array(z.object({
    text: z.string(), startMs: z.number(), endMs: z.number(),
    timestampMs: z.number().nullable(), confidence: z.number().nullable(),
  })),
  scenes: z.array(SceneSchema),
});
export type Spec = z.infer<typeof SpecSchema>;
export type SceneSpec = z.infer<typeof SceneSchema>;
