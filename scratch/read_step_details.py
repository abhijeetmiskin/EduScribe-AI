import json
import os

log_path = r"C:\Users\abhij\.gemini\antigravity-ide\brain\39267ab8-edff-416c-8d17-58b8a395844c\.system_generated\logs\transcript.jsonl"
if os.path.exists(log_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                step = data.get("step_index")
                if 2120 <= step <= 2165:
                    source = data.get("source")
                    type_ = data.get("type")
                    content = data.get("content", "")
                    print(f"--- STEP {step} ({source}/{type_}) ---")
                    print(content[:1500])
                    if "tool_calls" in data:
                        print("Tool calls:", data["tool_calls"])
            except Exception as e:
                pass
else:
    print("Log file not found")
