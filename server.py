#!/usr/bin/env python3
"""Dependency-free MCP server for the synthetic Home Safe? discharge demo."""
import json
import sys

SESSION = {"sources": {}}
ROLES = {"patient", "caregiver", "care_team"}
LOGISTICS = {"transport", "home_access", "equipment", "caregiver", "food", "follow_up"}

def text_result(value):
    return {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, indent=2)}]}

def quote_check(item, sources):
    refs = item.get("evidence", [])
    errors = []
    if not refs:
        return ["No source evidence supplied"]
    for ref in refs:
        source = sources.get(ref.get("source"))
        quote = ref.get("quote", "")
        if not source:
            errors.append("Unknown source: " + str(ref.get("source")))
        elif len(quote.strip()) < 12 or quote not in source:
            errors.append("Quote not found verbatim in " + str(ref.get("source")))
    return errors

def validate(payload):
    sources = SESSION["sources"]
    findings, errors = [], []
    logistics = payload.get("logistics", [])
    seen = set()
    for item in logistics:
        field, status = item.get("field"), item.get("status")
        local_errors = []
        if field not in LOGISTICS: local_errors.append("Unsupported logistics field")
        if field in seen: local_errors.append("Duplicate logistics field")
        seen.add(field)
        if status not in {"addressed", "gap_stated", "unclear", "not_stated", "not_applicable"}: local_errors.append("Invalid status")
        if status == "not_stated":
            if item.get("evidence"): local_errors.append("not_stated findings should not claim source evidence")
            if "not stated" not in item.get("detail", "").lower() and "not provided" not in item.get("detail", "").lower(): local_errors.append("Explain that the source does not state this")
        else:
            local_errors += quote_check(item, sources)
        finding = {"type": "logistics", "field": field, "status": status, "detail": item.get("detail", ""), "evidence": item.get("evidence", []), "check_errors": local_errors}
        findings.append(finding)
        errors.extend(local_errors)
    missing = sorted(LOGISTICS - seen)
    for field in missing:
        findings.append({"type": "logistics", "field": field, "status": "not_reviewed", "detail": "Model omitted this check", "evidence": [], "check_errors": ["Required logistics check omitted"]})
        errors.append("Required logistics check omitted: " + field)
    for item in payload.get("questions", []):
        local_errors = quote_check(item, sources)
        findings.append({"type": "question", "text": item.get("text", ""), "evidence": item.get("evidence", []), "check_errors": local_errors})
        errors.extend(local_errors)
    for item in payload.get("tasks", []):
        local_errors = quote_check(item, sources)
        role = item.get("owner")
        if role not in ROLES: local_errors.append("Owner must be patient, caregiver, or care_team")
        if not item.get("when"): local_errors.append("Timing must be stated or marked unclear")
        findings.append({"type": "task", "text": item.get("text", ""), "owner": role, "when": item.get("when", ""), "evidence": item.get("evidence", []), "check_errors": local_errors})
        errors.extend(local_errors)
    return {"source_check": "passed" if not errors else "issues_found", "limitations": ["Exact quote checks confirm provenance, not clinical correctness or whether the model found every issue.", "This demo does not decide whether discharge is medically safe."], "findings": findings}

def handle(msg):
    method = msg.get("method")
    if method == "initialize":
        return {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "home-safe", "version": "0.1.0"}}
    if method == "notifications/initialized": return None
    if method == "ping": return {}
    if method == "tools/list":
        return {"tools": [
            {"name": "prepare_discharge_review", "description": "Store synthetic or user-provided discharge notes and home needs in this local session. Returns source IDs, the required review fields, and a strict model task. Use exact short quotations from the supplied source text as evidence.", "inputSchema": {"type": "object", "properties": {"discharge_notes": {"type": "string"}, "home_needs": {"type": "string"}}, "required": ["discharge_notes", "home_needs"]}},
            {"name": "check_discharge_review", "description": "Deterministically validate a model-proposed discharge logistics review. Checks that all six logistics categories are present, evidence quotes occur verbatim in the local source texts, owners are from the allowed roles, and timing is stated. Does not verify clinical meaning.", "inputSchema": {"type": "object", "properties": {"logistics": {"type": "array"}, "questions": {"type": "array"}, "tasks": {"type": "array"}}, "required": ["logistics", "questions", "tasks"]}}
        ]}
    if method == "tools/call":
        p = msg.get("params", {}); args = p.get("arguments", {})
        if p.get("name") == "prepare_discharge_review":
            notes, needs = args.get("discharge_notes", ""), args.get("home_needs", "")
            if not isinstance(notes, str) or not isinstance(needs, str):
                raise ValueError("Both inputs must be text")
            if len(notes) > 20000 or len(needs) > 20000:
                raise ValueError("Each input is limited to 20,000 characters")
            SESSION["sources"] = {"discharge_notes": notes, "home_needs": needs}
            return text_result({"sources": ["discharge_notes", "home_needs"], "required_logistics_fields": sorted(LOGISTICS), "review_instructions": "For each required field, choose status addressed, gap_stated (a source explicitly says the need is unmet), unclear (sources conflict or are ambiguous), not_stated (no information is supplied), or not_applicable only if a source supports this. Include detail and evidence [{source, quote}] using exact source quotations of at least 12 characters, except for not_stated where evidence may be empty and state that information was not provided. Never treat silence as proof of a problem or invent a resolution. Questions: concise questions for the care team, each tied to source evidence. Tasks: only explicit actions, owner patient/caregiver/care_team, and timing copied from the sources or the word unclear; each tied to evidence. Omit no logistics category. This is a discussion aid, never a medical clearance."})
        if p.get("name") == "check_discharge_review":
            return text_result(validate(args))
    raise ValueError("Unsupported method or tool")

for line in sys.stdin:
    try:
        msg = json.loads(line); response = handle(msg)
        if response is not None and "id" in msg:
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": response}, ensure_ascii=False) + "\n"); sys.stdout.flush()
    except Exception as exc:
        if "id" in locals().get("msg", {}):
            sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32603, "message": str(exc)}}) + "\n"); sys.stdout.flush()
