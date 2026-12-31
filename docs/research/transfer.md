# Offline interface compatibility

2027-01-01 · [Decision](../decisions/ADR-023-transfer.md) · [Protocol](../../specs/34-future-expansion.md) · [Local procedure](../tutorials/transfer.md)

The available interfaces are local files and an aggregate report. This review grants no access to a running game. It applies the [source rules](../../specs/30-security-and-privacy.md), [feature boundaries](../../specs/09-feature-engineering.md) and [visual alignment limits](../../specs/15-computer-vision.md).

| Source and target | Frame, clock and available evidence | Decision and missing inputs |
| --- | --- | --- |
| Reviewed HLTV Mirage replay → 500 ms displacement | World units, X right, Y up. Native 64 Hz. Observer positions, live sides, round and continuous segment keys. | Approved for private analysis within existing grants. Compare 8 Hz to 4 Hz only at ticks divisible by 16. Score the target 32 ticks later in the same segment. |
| Recorded observer → player view | Observer teammate positions can exceed player visibility. Opponent counts are available for grouping. | Unsupported as a player policy. Identity and enemy state stay outside predictor inputs. Need a verified local observation mask. |
| Reviewed first-person clip → demo | Screen pixels with presentation times, a training family, no independent camera-to-world calibration or verified offset and drift. | No paired score. The earlier [visual check](../tutorials/vision.md) covered a training crop. No frames accessed here. Missing or withdrawn recordings are ineligible. |
| Earlier beacon study → gameplay video | Synthetic side label and artificial scene. No corresponding independent recorded labels. | Unsupported. The [visual benchmark](../experiments/beacon.md) cannot supply gameplay accuracy or positional truth. |
| Original Relay → demo | Metres, X right, Y down, local masked observations, 16 Hz. Actions and objective outcomes belong to the simulator. | Unsupported. Axis reversal alone cannot convert units, layouts, field of view or actions. |
| Original simulation → fresh simulation layouts | Same simulator required, paired controls and untouched families. | Blocked by P13-M02-T001. No layout selected, measured or retired. |
| Any input → game actions, live capture or client interface | No such output in the [offline contract](../../src/synapse/evaluation/transfer/__init__.py). | Forbidden. No process access, input generation, communication, client control or access bypass. |

A demo tick is 15,625 microseconds. Both clocks use phase zero relative to the native tick index. The pilot quality receipt must verify the selected profile, native rate and zero recorded clock error. Within a continuous segment, the target is the horizontal endpoint minus the current position. Drop interrupted targets and show missing support. No coordinate transformation, interpolation or extrapolation supplies ground truth.

The [behavior study](../experiments/behavior.md) used other target definitions and feature histories. Do not pool its speed errors with position error. The existing analyst-inspected validation match and spent test match cannot become a new unseen panel. For future video comparisons require specific consent, independent families, confirmed perspective, causal alignment and separately audited clock residuals before extracting a comparison.
