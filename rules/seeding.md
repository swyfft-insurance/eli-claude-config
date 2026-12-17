---
audited-by: []
---

# Seeding

## How to seed

Seed with `/eli--seed`. For manual seeding, `Swyfft.Seeding/CLAUDE.md` says which script to use, what each does, and when to clear `EFSeedingHistories`.

## Seeds leave out the agents by default

Seeding the agents takes a long time, and most of Eli's work doesn't need them.

- **Any error that comes from a test agent not being present means the agents need seeding.** To seed them, run `/eli--seed` with `-SyncAgents`.
- **Every other seed leaves the agents out.**

## Exit code 0 means done

Exit code 0 means the seed completed; never re-run it because you didn't see all the logs.
