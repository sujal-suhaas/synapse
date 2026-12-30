# 16 · Map intelligence

[Index](README.md) · P4 · spatial audit before features · [Delivery plan](../IMPLEMENTATION_PLAN.md)

The [generated calibration](../docs/tutorials/calibration.md) fixes bin edges, time accounting and height conventions. The [training preview](../docs/tutorials/private-pilot.md) uses world coordinates, 100-unit cells and a numeric Z cutoff of −128. It establishes no architectural floor boundaries.

## World coordinates are authoritative

Maintain a versioned map profile keyed by canonical map ID and build with observed valid bounds, axis orientation, height bands and calibration evidence. Keep native coordinates in world units. Start Mirage with a coordinate-only grid. Optional licensed backgrounds require provenance and independent calibration. No game assets ship here. Use original layouts for simulations.

For a north-up view after verifying orientation, choose positive uniform scale `s`, margins `a,b` and bounds. Project `u=a+s(x−xmin)` and `v=b+s(ymax−y)`. Invert by `x=xmin+(u−a)/s`, `y=ymax−(v−b)/s`. Apply zoom and pan separately. Fit from known landmarks when rotation or a different origin is needed. Test a held-out landmark. If vertical floors overlap, filter by Z band and show unknown height separately.

## Mirage overlay

The [optional licensed background](../docs/tutorials/forecasting.md#optional-licensed-drawing) uses a 1024-pixel square, top-left world point (−3230, 1713) and five units per pixel. Apply the world transform before camera zoom. Restrict to the audited builds on recorded playback. Any missing or unrecognized drawing leaves the coordinate grid intact. Playback displays recorded samples at 16 Hz. Endpoint review uses independent markers at 500 ms.

## Visualization and aggregation

Use world-space bins with explicit origin, dimensions, map version, team/side, phase and time range. Plot dwell seconds from valid adjacent timestamps only. Normalize occupancy by valid player-seconds and report excluded gaps. Death, damage or objective counts are different measures. For rates show the opportunity denominator. Leave empty bins unmeasured. Compare players only under matched filters.

Provide switchable trajectories, team traces, positioning, deaths, engagements, objective sites, common rotations, prediction and actual endpoints, residual arrows and a scrubbed round timeline. Break paths at discontinuities, round changes, deaths and teleports. Do not draw a path along a straight predicted arrow as if the intermediate positions were predicted. Display uncertainty in inferred region or route labels.

## Observability and tests

Map annotations may inform offline analysis. Keep projected enemy positions and future route summaries out of features. Adding line of sight requires calibrated geometry, pose, direction, smoke, flash, occlusion and timing with measured false-visible errors. Exclude uncertain visibility. Distinguish actual sight, teammate reports and hypothetical view cones.

Verify four corners, cardinal yaw, a known distance, round-trip error below 0.5 screen pixel on synthetic points, zoom anchoring, bin totals and missing imagery fallback. Check real calibration independently. If it fails, retain world grid and suppress misleading overlays. Downsample display geometry only. Preserve raw scoring coordinates.
