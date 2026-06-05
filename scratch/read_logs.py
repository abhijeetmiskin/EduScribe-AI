import json
import os

log_path = r"C:\Users\abhij\.gemini\antigravity-ide\brain\39267ab8-edff-416c-8d17-58b8a395844c\.system_generated\logs\transcript.jsonl"
if os.path.exists(log_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                if data.get("source") == "USER_EXPLICIT":
                    print(f"Step {data.get('step_index')}: {data.get('content')}")
            except Exception as e:
                pass
else:
    print("Log file not found")
