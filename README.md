# AAWC

Development repository for AGOT Alternate World Compatch. The checkout is Git-first: it contains one current AAWC source tree and one current dependency source tree, not a local archive of old releases.

## Current layout

- `mod/` — current AAWC source and transport descriptor (`1.11.6.9`, holding-local Light Footmen lifecycle candidate over the accepted `1.11.6.8` local-sourcing slice and completed `1.11.6.2` icon redraw; Stage 6 diagnostic baseline `1.11.6.1`; production baseline `1.11.5.17`).
- `dependencies/` — current Dependencies source and descriptor (`1.1.2`). Large binary art is tracked with Git LFS.
- `docs/` — authoritative master documentation.
- `evidence/stage2/` — the small retained Stage 2 validation and rendered-continuation records.
- `evidence/stage1-authority/` — the two inputs still required by the retained Stage 1 authority validator.
- `catalogue/stage3/` - authoritative Stage 3 candidate source, schema guide and inert generated artifacts.
- `catalogue/stage5/` - authoritative Stage 5 identity-migration policy contract.
- `evidence/stage3/` - hash-verified historical catalogue inputs and focused compiler/package receipts.
- `scripts/` — current packaging, installation, staging, and Stage 1/2 validation tools and the Stage 3 catalogue compiler.
- `release/` — the retained `1.11.5.17` baseline package/manifest and the local `stage6-diagnostic/` candidates pending lifecycle validation. Large dependency archives belong on GitHub Releases and are ignored locally after publication.
- `archive/pre-cleanup-2026-11-11/` — recovery metadata and restore tooling for the one-time pre-Git snapshot.

The former `versions/`, historical `playtest/`, duplicated extraction, older-stage evidence, and obsolete test/tool trees are not part of the current layout.

## Setup on another PC

Install Git LFS before cloning, then run `git lfs install` and clone normally. Python tools derive repository-owned paths from their own checkout. The default CK3 profile is `%USERPROFILE%\Documents\Paradox Interactive\Crusader Kings III`; set `AAWC_CK3_USER_DIR` when yours differs. Set `AAWC_CK3_EXECUTABLE` for tools that stage or launch CK3.

Focused clone/layout verification:

```powershell
python -X utf8 -B scripts/test_aawc_portable_paths.py
```

## Branches, package, and release

`main` contains only the latest verified packaged build. Development for each B-level version (the first two version components) happens on a matching branch such as `1.11`. The branch is created from the current verified `main` release and tracks `origin/1.11`; do not develop directly on `main`.

To promote a B-level branch: complete the focused validation, update the descriptors and master documentation, package the next `a.b.c.d` release, commit the package/manifest/evidence/docs on that B-level branch, push it and its version tag, then fast-forward or merge that verified release commit into `main` and push `main`. A future B-level line starts only from the then-current verified `main` commit (for example, create `1.12` from the released `main`, configure `origin/1.12`, and develop there). This preserves `main` as the working release while each active B-level line has an isolated development branch.

1. Update both AAWC descriptors and the master documentation for the new version.
2. Run `python -X utf8 -B scripts/build_aawc_release.py`. The builder replaces the prior AAWC artifacts in `release/` so the checkout never accumulates local versions.
3. Run the focused Stage 1/2 checks and exact source/archive/manifest parity verification documented in the master.
4. Commit source, the current package/manifest, evidence, and documentation together on the active B-level branch.
5. Create the release tag, push the branch commit and tag, promote that verified commit to `main`, and push `main`. Attach any intentionally retained large dependency archive to the GitHub Release rather than Git history.

## Historical recovery

The one-time snapshot is commit `46b0dafcb401a5c228bd30649cde43a3723cc960`, branch `archive/pre-cleanup-2026-11-11`, annotated tag `pre-cleanup-2026-11-11`, and the matching GitHub Release. It retains the complete `1.10.x.x` verified baseline, active pre-cleanup work, documentation, tooling, and non-save evidence. Pre-1.10 release folders and machine-local `.ck3` saves were deliberately excluded by user direction. See `archive/pre-cleanup-2026-11-11/README.md` for restoration.

Stage 4 is complete at `1.11.4.8`. Player travel, direct AGOT reclaim/colonization, instant AI colonization, and new-holding funding share the exact cohort reservation/commit API. Ordinary wilderness and ruin expansion uses centralized 250/500 per-slot population, gold, prestige, and piety costs. The county-view expedition tooltip classifies wilderness and ruins independently and displays all three currency costs alongside population. Pending settlements and colony lifecycle behavior preserve the Stage 1/2/3 boundaries. The current release also registers its exact reservation variables through reachable source initialization, guards a first-use reservation state lookup, and encodes every Stage 4 runtime text file with CK3's required UTF-8 BOM. The direct rendered acceptance was performed on the payload-equivalent `1.11.4.7` candidate; `1.11.4.8` is the exact parity rebuild after two trailing blank lines were normalized. Implementation, regression evidence, package provenance, and the precise rendered-certification boundary are recorded in the master documentation.

Stage 5 begins at policy baseline `1.11.5.0`, which preserves the verified
`1.11.4.15` gameplay payload while freezing the implementation contract for
source-majority missing provenance, owner-alignment departure weighting,
identity-aware neighboring destinations, war displacement, and conservative
CaFG marginal reconciliation. The adapter is not active in `.0`; implementation
and live CK3 validation belong to subsequent `1.11.5.x` builds.

Stage 5 physical identity transaction integration is complete in `1.11.5.12`. Native adjacent routing now commits exact AAWC cohort transfers and independent CaFG culture/faith debt and credit, with persistent recovery, guarded refunds, retry protection and one refresh per changed county/axis. All 89 focused Stage 5 tests pass. Direct CK3 testing and native-save audits confirm save/load recovery, normalized factors, conserved residents and identity-neutral births/deaths/aging. The current `1.11.5.17` package carries the Stage 3 population-display repairs, flavor cleanup, and refreshed chain-specific construction icons; no contribution or balance value changed. Exact hashes, audit scope, and the native-render boundary are recorded in the [master documentation](docs/AGOT_Alternate_World_Compatch_Documentation_Master.md).
