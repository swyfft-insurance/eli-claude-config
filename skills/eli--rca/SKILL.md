---
name: eli--rca
description: Write a Root Cause Analysis (RCA) for a YouTrack ticket: the only headings it uses, their order, and how a correction is posted.
---

# RCA

An RCA on a ticket uses only these headings, in this order, skipping any with nothing to say (no Lessons Learned, Action Items, Glossary or Appendix):
- **`## Root Cause Analysis: <subject>`**: one line naming what failed.
- **Scope**: the exact records covered (quote ids, policy numbers, configs, environment), in one or two sentences.
- **Root cause**: the mechanism, each claim carrying the file:line, query or log line that proves it, with hypothesis and proven labeled separately.
- **Timeline**: dated events, one per line, only when the *when* explains the *why* (a window the defect was live, a gap that explains a self-heal, two changes that only broke together, a recurrence). Omit it when the cause is a state.
- **Customer impact**: what was charged, shown or sent wrongly. Write "None" only when the defect looked customer-facing and wasn't. Otherwise omit the section.
- **Conclusion**: the disposition in the first three words: not a defect, fixed, spun off to SW-XXXXX, or no action with reason.

A correction is a new comment headed `## Correction` that names what the earlier RCA got wrong. Never edit the original.
