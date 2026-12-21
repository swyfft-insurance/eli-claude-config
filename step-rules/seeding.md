---
audited-by: []
---

# Seeding

## How to seed

Seed with `/eli--seed`. For manual seeding, `Swyfft.Seeding/AGENTS.md` says which script to use, what each does, and when to clear `EFSeedingHistories`.

## Seeds set up only the test agents

Every database seed sets up the test agents without syncing every agency and agent from IMS (`-skipSyncAgenciesAndAgents $true`), which is cheap.

- **An empty Core database needs the full sync once.** A new machine, or a Core database that was dropped and recreated, has no agencies or producer locations, so a seed with the flag fails there. Seed it once with `/eli--seed` and `-SyncAgents`, which runs the full agency and agent sync.
