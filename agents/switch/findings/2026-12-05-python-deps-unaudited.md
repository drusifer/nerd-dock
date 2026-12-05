# SEC-007: Python dependencies are unlocked and not part of security-scan

- **Severity:** Low — no known advisory today, but a new or compromised release would be installed without any gate.
- **Status:** Open
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-05 / Switch
- **Affected:** `pyproject.toml:23` (`typesafe-sdk>=0.7` and the other open ranges), `Taskfile.yml:116-119`
- **Class / reference:** CWE-1357 (reliance on an insufficiently controlled component)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Switch | Add a lockfile-based `security-scan-python` target and include it in `security-scan` | Next sprint |
| Tank | Record the lockfile and gate in `docs/SDLC.md` | With the target |

## Evidence

- **Reproduce / detect:** `bobp make security-scan` runs gitleaks only; no `uv.lock` in the repository.
- **Observed:** Ad hoc `uvx pip-audit -r <19 pinned versions from the installed pipx environment> --no-deps --disable-pip`: "No known vulnerabilities found". typesafe-sdk 0.7.6 metadata names TypeSafe AI, MIT, repository `github.com/typesafe-ai/typesafe-sdk-python`; a text search of its source found no subprocess, eval, pickle or telemetry use.
- **Confidence:** High for the gap; Medium for provenance (local metadata only, not checked against the publisher).

## Impact and Reachability

Runtime dependency that receives the TypeSafe key and dictated text. `pipx install` resolves the newest matching release each time.

## Recommendation

- **Fix:** Add `uv.lock` and the scan; consider `typesafe-sdk>=0.7,<0.8` as it is pre-1.0.
- **Verify:** `bobp make security-scan` runs both scans and passes.
- **Alternatives rejected:** None

## Risk Acceptance

Not accepted
