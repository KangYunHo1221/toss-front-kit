# Toss Front Kit · project context

A Korean guide and USB preflight for owners of retired Toss Front units who want to compare a specific LineageOS 18.1 starting point with one community Android 13 case. Independent project, MIT for original materials.

- [README](../../README.md) is the entry point. [Browser demo](../index.html) uses example data, a local clock and an in-memory focus timer. No backend or telemetry.
- [Skill](../../skills/toss-front-check/SKILL.md) is self-contained. Its scripts/front.py holds the only device reader and SHA-256 references. The root front.py delegates to it.
- CLI schema 1 provides source, status, boolean checks, a localized note and write_authorized=false. No stored device records. Preserve the distinction between demonstration, USB observation and local file matching.
- Evidence is one unit, an initial wipe, then successful boot and reconnect. See [case notes](../guide.md), [recovery](../recovery.md) and [desk use](../desk.md). No automatic flash, stock conversion, private launcher, ROM or APK distribution.
- Future evidence should identify model family, build, stage and outcome without identifiers. Do not loosen checks from a single anecdote.

Handoff: keep the first run harmless, inspect only requested hardware, and keep failures visible.
