# Home Safe? — contest entry brief

**What it does:** A local discharge-to-home readiness discussion aid. It compares fictional discharge notes with a person's stated home needs, surfacing logistics to resolve, questions for the care team, and explicit actions with owners and timing.

**Problem and audience:** Patients and caregivers can leave with plans that do not account for transport, access to the home, equipment delivery, caregiver availability, food, or follow-up. This tool is for patients, caregivers, and care teams reviewing those practical details before or after a discharge conversation.

**Portable Computer and local inference:** Perplexity Portable Computer is the harness. A local PPLX 27B or Qwen 3.8 27B model on the Dell Pro Max with GB10 and 128 GB unified memory extracts and organizes the source facts. A dependency-free local Python stdio MCP server stores the supplied texts for the session and checks required category coverage, exact evidence quotations, task owners, and timing. It checks structure and provenance, not clinical correctness.

**Off-device processing:** None. No external model, API key, network service, or analytics.

**Dell system:** Dell Pro Max with GB10, 128 GB unified memory.

**Data and safety:** The included case is invented. The tool does not diagnose, recommend treatment, or determine whether discharge is medically safe. It flags logistics and questions for human review; a qualified care team must resolve them.
