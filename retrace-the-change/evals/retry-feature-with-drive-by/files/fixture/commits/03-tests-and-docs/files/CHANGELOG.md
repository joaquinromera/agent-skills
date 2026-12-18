# Changelog

## [Unreleased]

### Added

- Retry transient bank errors (timeouts, 429, 502-504) with exponential backoff, up to 3 attempts.

## [1.4.0] - 2026-09-30

### Added

- Idempotency key on every transfer request, so the bank ignores duplicates.
