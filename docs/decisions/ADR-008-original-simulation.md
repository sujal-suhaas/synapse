# ADR-008 · Keep interaction inside an original simulation

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Accepted for planning

## Context

A forecast from a fixed recording cannot expose how an agent responds to consequences it creates. A commercial game controller is outside scope.

## Problem

Where can the project compare policies on known actions and rewards with repeatable ground truth?

## Options considered

Continue with recorded-only evaluation, implement an original 2D fixed-step simulator or build a more expensive original 3D environment.

## Decision

Begin with original top-down scenarios, per-agent visibility and a Gymnasium-compatible boundary. Compare scripts, cloning and PPO in that environment. Study real gameplay only through authorized offline evidence.

## Reasoning

The project can specify timing, objectives, allowed actions and hidden state exactly. Controlled changes make failures easier to reproduce.

## Advantages

Headless training, deterministic replay checks and no dependency on proprietary assets or game-client integration.

## Disadvantages

Simplified mechanics produce a domain gap. Agents may exploit the reward function or simulator bugs.

## Consequences

Keep episode seeds and actions, measure goals independently of reward and reject unsupported weight transfer. Never infer actual game competence from a simulator metric.

## Reconsideration criteria

Consider richer original dynamics only if a measured transfer gap warrants the new resource cost. Review recording and data permissions independently.

[Simulation evidence](../research/simulation-and-transfer.md) · [World contract](../../specs/17-simulation-engine.md)
