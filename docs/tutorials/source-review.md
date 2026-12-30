# Review a source before import

[Source policy](../../specs/06-data-acquisition.md) · [Rights decision](../decisions/ADR-007-permissions-and-observations.md) · [Evidence tests](../../tests/acquisition/test_rights.py)

## Checklist

1. Identify the provider, the recorder and applicable terms. Verify permission to acquire, store and inspect the exact files. A download button, repository visibility or code license without a connection to the material is insufficient. Obtain applicable written permission for HLTV material. Resolve conflicting claims first.
2. Keep the original evidence, notice, approved file list, limitations and reviewer notes in private storage. Assign the record a random 32-character lowercase hexadecimal reference. Keep paths, links, player identifiers and consent documents outside the public repository and the browser address bar.
3. Register one source for the reviewed selection. Check category and file count. Review retention and any cutoff. An intake approval covers private copying, checksum verification and a bounded header inspection. Record separate decisions for analysis, training and disclosure. A developer test fixture accepts only intake approval.
4. Check that the evidence covers every selected item and operation. Deny unclear terms. If a selection changes, review a new scope. A repeated file under another source keeps separate decisions.
5. Withdraw promptly when permission ends. Stop affected work, identify every affected derivative and review retention privately. Preserve originals. Never infer permission from remaining copies or reuse a snapshot to restore a withdrawn grant.

## Catalog fields

| Field | Meaning and validation |
| --- | --- |
| Source ID, category, provider | Random internal ID. Professional covers tournament and HLTV with written consent. Personal covers operator recordings and private developer fixtures. The latter label describes the engineering use and makes no claim about the participants. Simulated covers original generated data. |
| Scope and file count | Internal SHA-256 binding to the selected inputs and a positive count. A selection fingerprint identifies the scope before reading content. Content SHA-256 is a separate verification step. |
| Retention | Until review, or until expiry with a mandatory UTC cutoff. An expiry blocks use and prompts retention review. Nothing is deleted automatically. |
| Review ID, revision, purpose | Immutable random ID, increasing source revision and exactly one of intake, analysis, training or disclosure. Only the newest decision for each purpose is current. |
| Decision and basis | Allow with provider-specific evidence, deny for insufficient evidence or withdraw with a rescission record. A review cannot create rights that its evidence lacks. |
| Evidence, reviewer, time | Private opaque reference, local reviewer role and server-recorded UTC instant. Optional offset-aware expiry normalizes to UTC and is exclusive. The reviewer checks the evidence. The app validates the reference format only. |
| Effective status | Unknown, expired, denied, withdrawn or awaiting recheck blocks use. After a restore, positive decisions require a fresh review in the new catalog. |
| Frozen permission | Exact source, selection scope, purpose, intake review and purpose review. Recheck every member when resuming, reading or publishing. Replacing an approval invalidates the old binding even if the replacement allows the same use. |

An active grant is only the rights check. Parser support, quality, grouping, split isolation and training approval are independent requirements. The [data model](../architecture/data-model.md) describes future derivative records. No dataset version or model is created here.
