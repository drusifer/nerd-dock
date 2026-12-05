# SEC-005: Environment variables can redirect Jev requests or log dictation (jev_judge)

- **Severity:** Low — needs control of the app's environment, but then the API key and dictated text can go to another host, or dictated text can be written to the app log.
- **Status:** Closed (fix verified)
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-05 / Switch
- **Affected:** `nerd_dock/jev_judge.py:39-47`, typesafe-sdk 0.7.6
- **Class / reference:** CWE-532 (sensitive data in logs), CWE-15 (external control of a setting)

## Next Action

None. Verified 2026-12-05 (Switch): `jev_judge.py` pins `base_url` and holds the SDK logger at WARNING after import. Offline probe in a fresh process with both hostile variables set and a blocked transport: request URL `https://api.typesafe.ai/v1/systemone`, marker text absent from log and error. Regression test in `tests/test_best_cleanup.py`.

## Evidence

- **Reproduce / detect:** Offline script with a mock transport, fake key and made-up marker text, using the app's `basicConfig(level=INFO)`.
- **Observed:** Default environment: request URL `https://api.typesafe.ai/v1/systemone`, marker not logged. With `TYPESAFE_BASE_URL=http://example.invalid` and `TYPESAFE_LOG_LEVEL=debug`: the request went to the `http://` host and the marker appeared in the app log (the SDK logs request bodies; only headers are redacted).
- **Confidence:** High

## Impact and Reachability

Runtime, only on the Best (Jev) path. Neither variable is set by the project. The user guide says transcripts are not logged; a debug variable breaks that.

## Recommendation

- **Fix:**
  ```diff
   MODEL = "jev-latest"
  +BASE_URL = "https://api.typesafe.ai"
  @@
           from typesafe_sdk import RetryPolicy, TypeSafeClient

  +        # Debug level logs request bodies, which hold the dictation.
  +        logging.getLogger("typesafe_sdk").setLevel(logging.WARNING)
           return TypeSafeClient(
               api_key=key,
  +            base_url=BASE_URL,
               model=MODEL,
  ```
- **Verify:** Trin's test, then `make test` and `make lint`. Check whether `OPENAI_LOG=debug` has the same effect for Inkling (not verified here).
- **Alternatives rejected:** Unsetting the variables in `main()` would affect unrelated child processes.

## Risk Acceptance

Not accepted
