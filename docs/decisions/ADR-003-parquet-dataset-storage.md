# ADR-003 · Immutable Parquet partitions and lazy windows

[Decision index](README.md) · Recorded 2026-12-29 · **Status** Proposed

## Context

Consecutive histories share most of their observations. Storing expanded tensors repeatedly can exhaust the processed-data allocation.

## Problem

How should learning batches read ordered histories efficiently without obscuring split and feature lineage?

## Options considered

CSV supports manual inspection. A row-per-tick SQL table couples training to catalog traffic. Dense arrays suit fixed shapes. Partitioned columnar files can bind immutable rows to several window profiles.

## Decision

Trial Parquet and Zstandard compression for versioned rows. Store compact valid-anchor indexes and assemble bounded windows on demand.

## Reasoning

Column projection and immutable shards let independent readers reuse the same evidence. Rebuilding one partition can preserve unrelated artifacts. The actual speed and compression ratio require measurement.

## Advantages

Less duplication, explicit types, inspectable masks and separate control-plane storage.

## Disadvantages

Codec overhead, small files and random reads can hurt throughput. Overlap at chunk boundaries risks missing or repeating anchors.

## Consequences

Measure row groups, read amplification, peak RAM and mixed readers. Validate streamed keys and masks against a direct reference. Retain a regenerable dense cache only when evidence justifies it.

## Reconsideration criteria

Reconsider if partition tuning still misses the throughput or storage envelope, or if a required data type cannot round-trip through the chosen readers.

[Capacity arithmetic](../research/laptop-budget.md) · [Dataset contract](../../specs/08-dataset-engineering.md)
