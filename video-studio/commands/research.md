---
description: Build or refresh craft expertise (playbooks) with the expertise protocol, or add graded evidence for a single claim.
argument-hint: <domain: story|directing|color|type|motion | or a single question>
---
Topic: $ARGUMENTS

**A domain (craft expertise).** Follow `00-methodology/EXPERTISE-PROTOCOL.md`.
1. The brief is `00-methodology/briefs/<domain>.md`. For a new domain, write a brief in the same shape first.
2. Dispatch **one** research agent per domain, and at most 5 at once. Its prompt must include the protocol, `00-methodology/PLAYBOOK-TEMPLATE.md`, the brief, the output path `knowledge/playbooks/<domain>.md` and the search budget.
3. When the playbook returns, the director reviews it against protocol §5 (red-team) before any skill uses it. Reject platitudes, rules missing Cue/Action/Check, and MUSTs tagged below E4.
4. Propagate: update the skills and agents that load this playbook (see `knowledge/TAXONOMY.md`).

**A single claim (a number, a vendor fact, a spec).** Follow `00-methodology/RESEARCH-METHOD.md`.
1. Use primary sources first, and test what can be tested (`[T]`).
2. Tag `[E?·V?·YYYY-MM]` with a URL, and log conflicts in `knowledge/CONTRADICTIONS.md`.
