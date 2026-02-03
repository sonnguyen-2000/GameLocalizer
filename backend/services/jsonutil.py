import json

def issues_to_json(issues) -> str:
    try:
        return json.dumps(issues or [], ensure_ascii=False)
    except Exception:
        return "[]"

def issues_from_json(s: str):
    try:
        return json.loads(s or "[]")
    except Exception:
        return []
