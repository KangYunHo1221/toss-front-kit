# Maintaining the reference

Goal: help a reader decide whether a documented, single-device experience applies to their own retired device. Keep the README, skill, diagnostics and sample UI consistent.

Start on main with `git status --short --branch`, `git log --oneline -8` and [service context](service-context.md). Inspect any current PR before making changes. First publication uses main directly.

| Item | Evidence at initial release |
| --- | --- |
| Build | No build step. Python standard library and a standalone web page |
| Tests | Nine offline tests passed, including device selection, changed transport and hash mismatch |
| Data | Three raw image hashes plus optional archive matched locally. No images distributed |
| Runtime | Both CLI entry points use the same helper. No live device needed for demo |
| Browser QA | Seven viewport widths, five starting states, clock, timer and prompt controls |
| Limits | USB helper tested on simulated transports. One historic hardware case, no generalized success or physical recovery guarantee |

1. Run `python3 -m unittest discover -s tests -v` and `python3 -I front.py demo --json`. Check both good and failing inputs for every added case.
2. Open docs/index.html offline. Check keyboard controls, narrow screens, timer, sample label, prompt and links. No third-party requests on load.
3. Review staged files, file sizes, personal data and links. Keep code and documentation changes scoped and make the guide version clear.
4. Priorities: triage redacted compatibility reports, improve USB error explanations, then update reference cases with independent evidence. No account, cloud, billing or firmware hosting planned.

Restart prompt: Read AGENTS.md and the service context, check the branch and tests, then verify the next open compatibility report without touching hardware or publishing personal data.
