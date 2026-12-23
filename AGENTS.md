# Using this kit with an AI assistant

Respond in the user's language. This is a read-only reference for a privately owned, retired Toss Front running a specific unofficial LineageOS 18.1 build. A repository link does not authorize device access.

1. Read [the diagnostic skill](skills/toss-front-check/SKILL.md). The root wrapper and the skill use the same Python helper. Commands from the repository root start with `python3 -I front.py`.
2. For an explanation or a demo, do not contact hardware. For a requested USB inspection first confirm ownership, that the device is retired from payment use, and the starting OS. Respect already provided answers. If the assistant has no shell, explain how to share just the redacted JSON.
3. Do not treat a property match, hash match or return code as permission to write. This kit includes no flash, reboot, reset, unlocking or credential migration operations. Never transplant one device's backup, addresses or pairing.
4. Route questions to [identification and backup](docs/guide.md), [recovery choices](docs/recovery.md) or [daily use](docs/desk.md). Never request raw serials, full logs, pairing codes or payment data in public.
5. For code changes, keep the device command allowlist limited to local transport discovery and named getprop reads. Run `python3 -m unittest discover -s tests -v` and `python3 -I front.py demo --json`. Keep the demo free of network requests, telemetry and personal artifacts.
