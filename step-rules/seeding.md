---
audited-by: []
---

# Seeding

## How to seed

Seed with `/eli--seed`. For manual seeding, `Swyfft.Seeding/AGENTS.md` says which script to use, what each does, and when to clear `EFSeedingHistories`.

## Seeds leave out the agents by default

Seeding the agents takes a long time, and most of Eli's work doesn't need them.

- **Any error that comes from a test agent not being present means the agents need seeding.** To seed them, run `/eli--seed` with `-SyncAgents`.
- **Every other seed leaves the agents out.**
