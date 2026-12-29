# 31 · GitHub workflow

[Index](README.md) · [Hosted repository](https://github.com/sujal-suhaas/synapse) · [Delivery plan](../IMPLEMENTATION_PLAN.md)

## Repository and ownership

Use local `main` as the reviewed integration line. Branch by scoped task using `feat/`, `fix/`, `docs/`, `research/`, `experiment/` or `refactor/` and a descriptive suffix. Include the plan ID when applicable. Assign one owner per task and coordinate changes to shared schemas, ledger and lockfiles. Use focused conventional commits and inspect the complete staged diff.

Publication requires explicit owner confirmation of GitHub account or organization, repository name, visibility and licensing decision. Review commit metadata, history, source permissions, contributor policy and contact route first. The [initial hosting decision](../docs/development/github.md) came after P0. A new remote, change of visibility, license, release, funding configuration or LFS policy requires its own decision.

## Tracking after approval

Map each plan milestone to the matching stable ID and title in GitHub. One independently reviewable task may become an issue with its dependencies, plan link, evidence, size and assignment. Keep the ledger authoritative for local continuation. Triage bugs with a sanitized reproduction, proposals with a falsifiable outcome and research with a predeclared comparison. Use discussions for open-ended questions. Do not post private material.

Use labels for type, component and support needs. See [project workflow](../docs/development/github.md) for the vocabulary and issue mapping. A pull request links plan ID and issue, summarizes scope and changes, includes tests and limitations, updates docs and identifies privacy, migrations, data rights and performance impact. Respect separate evidence for real hardware.

## Checks and release

P0 runs offline documentation validation on push and pull request with read-only repository access and immutable action pins. Avoid secret-bearing triggers for untrusted changes. Add locked dependency validation, lint, types and CPU tests with P1 code, frontend lint, tests and build with P2, and a synthetic ML smoke test with model code. Keep GPU and private-file verification local. Re-evaluate hosted costs before enabling heavy jobs.

Use [Semantic Versioning](https://semver.org/) with independently versioned data, feature, API and checkpoint schemas. Review backward compatibility, upgrade path, evidence, release notes, known limitations and rollback before any release. Update [CHANGELOG.md](../CHANGELOG.md) on meaningful changes. Tag only tested, documented, authorized milestones.
