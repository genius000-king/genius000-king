# قالب المهارة (Skill) — معيار التقطير من البحث إلى التشغيل

> كل مهارة في `.claude/skills/<name>/SKILL.md` تتبع هذا القالب حرفياً.
> المهارة ليست ملخّصاً للبحث. المهارة = **إجراء + قواعد إلزامية + افتراضات قابلة للتجاوز + بوابات فحص**، وكل بند يشير لدليله.

## قواعد التقطير

1. **فقط T و E1–E4 تصير "قاعدة" (MUST).** E5 تصير "افتراضاً" (DEFAULT — يُعدَّل بالتجربة). K لا تدخل المهارة إلا موسومة `UNVERIFIED`.
2. **كل قاعدة تحمل مرجعاً**: `(→ research/05§4, C-05-012)` كي ينزل الوكيل إلى الدليل عند الشك.
3. **الطول:** SKILL.md ≤ 400 سطر. التفاصيل الطويلة (جداول ضخمة، كود طويل) في `references/` داخل مجلد المهارة أو بالإشارة لملف البحث.
4. **الأرقام قبل الصفات.** "ease-out قوي" ❌ ← `cubic-bezier(0.16,1,0.3,1)، 18–24 إطار @30fps` ✅
5. **صيغة الأمر.** تُكتب للوكيل المنفّذ بصيغة إجرائية، لا بصيغة مقال.
6. **الإنجليزية للجسم التقني** (دقة المصطلح، توافق مع الأدوات)، وعنوان/وصف عربي مختصر مقبول.

## الهيكل الإلزامي

```markdown
---
name: <kebab-case>
description: <متى تُستدعى هذه المهارة — جملة أو جملتان محددتان، تذكر المحفّزات>
---

# <Skill title>

## Scope
ما تغطيه وما لا تغطيه (وأي مهارة أخرى تغطيه بدلاً منها).

## Inputs → Outputs (contract)
- Inputs: الملفات/الحقول المتوقعة (مثلاً `script.yaml`, `shot.json`, `bible/style.md`)
- Outputs: الملفات المنتَجة بأسمائها ومساراتها وصيغها

## Procedure
خطوات مرقّمة. كل خطوة: فعل + أداة + معيار انتهاء.

## Rules (MUST)  — evidence T/E1–E4 only
- قاعدة. (→ مرجع)

## Defaults (tunable) — E5 / practitioner heuristics
| Parameter | Default | Range | Why | Ref |

## Decision rules
- IF <condition> → <action>  (→ ref)

## Quality gate (self-check before handoff)
- [ ] فحص قابل للقياس (أداة/أمر/عتبة)

## Failure modes → fixes
| Symptom | Cause | Fix |

## Tools & commands
أوامر ومسارات `video-studio/tools/*` المختبرة.

## References
- research/NN-*.md §§ ...
```
