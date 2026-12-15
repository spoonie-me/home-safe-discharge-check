# Home Safe?

**A local discharge-to-home readiness discussion aid.** It brings together the written discharge plan and the person's stated needs, then helps surface unanswered logistics, questions for the care team, and actions with an owner and timing.

It does not decide whether a discharge is medically safe. It does not prescribe, recommend treatment, or replace a clinician or social worker.

## Demo

Use `examples/synthetic-case.json` as the input. It deliberately contains a mismatch: the plan says a ride should be arranged today, while the person says they do not have one. The second-floor apartment and unavailable elevator also need discussion against the scheduled walker delivery. The demo should flag the facts and ask the team to resolve them; it must not decide whether the person can be discharged.

## What the local model does

1. Reads the notes and needs through `prepare_discharge_review`.
2. Extracts status for six categories: transport, home access, equipment, caregiver, food, and follow-up. Each is marked addressed, gap_stated, unclear, not_stated, or not_applicable.
3. Drafts source-grounded questions and separates explicit tasks by patient, caregiver, and care team.
4. Calls `check_discharge_review` with its proposed structured review.

Plain Python checks that all six categories are covered, evidence quotes (at least 12 characters) are exact substrings of the original text, each task owner is an allowed role, and task timing is stated or marked unclear. Missing source information is represented as not_stated, never silently converted into a gap. The checker validates provenance and structure, not whether the model understood the clinical situation correctly.

## Run with Perplexity Portable Computer

- Python 3.10+; no pip packages.
- Intended system: Dell Pro Max with GB10 and 128 GB unified memory.
- Intended model: PPLX 27B or Qwen 3.8 27B, running locally (one model at a time).

Configure a stdio MCP server in Portable Computer with command `python3` and argument `/absolute/path/to/server.py`. Start the local model and ask it to use `prepare_discharge_review` with the two fields from the sample JSON, return the six-category review, then call `check_discharge_review`. The MCP server must remain running for both calls because it holds the source text in that local process session. Prompt the model to return the checker result to the user with every issue clearly marked for human follow-up.

The server uses newline-delimited JSON-RPC on stdin/stdout and makes no network requests. It has no cloud model, API key, analytics, or external data dependency. Portable Computer configuration labels can differ by app version; the contest demo should be smoke-checked in the installed app.

## Test data and privacy

The included case is invented for this demo. For evaluation, add more openly licensed or synthetic cases with hand-authored expected gaps, ambiguous details, and no-gap scenarios. Do not use real patient, customer, or confidential data in the contest repository or demo.

## Quality assurance

Run the dependency-free checks with `python3 -m unittest -v`. They cover a source-grounded pass case, fabricated quotations, omitted categories, unapproved task owners, tool registration, and the input size limit.

## Known limits

- Exact quote checks do not prove the source was interpreted correctly or that every issue was found.
- The six categories are a practical checklist, not a complete discharge assessment.
- The tool cannot determine urgency, clinical appropriateness, or medical clearance.
- A human care team must resolve all flagged gaps and ambiguous items.

## License

MIT. See `LICENSE`.
