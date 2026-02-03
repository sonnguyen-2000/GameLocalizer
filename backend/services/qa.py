import re

VAR_PATTERN = re.compile(r"\{\d+\}")
ESC_N_PATTERN = re.compile(r"\\n")
TAG_PATTERN = re.compile(r"<\/?[^>]+>")

def extract_tokens(text: str):
    text = text or ""
    return {
        "vars": set(VAR_PATTERN.findall(text)),
        "nls": set(ESC_N_PATTERN.findall(text)),
        "tags": set(TAG_PATTERN.findall(text)),
    }

def compute_issues(raw: str, translated: str):
    raw_t = extract_tokens(raw)
    tr_t = extract_tokens(translated)

    issues = []
    missing_vars = sorted(list(raw_t["vars"] - tr_t["vars"]))
    missing_nls = sorted(list(raw_t["nls"] - tr_t["nls"]))
    missing_tags = sorted(list(raw_t["tags"] - tr_t["tags"]))

    if missing_vars:
        issues.append({"type": "missing_vars", "items": missing_vars})
    if missing_nls:
        issues.append({"type": "missing_newlines", "items": missing_nls})
    if missing_tags:
        issues.append({"type": "missing_tags", "items": missing_tags})

    return issues
