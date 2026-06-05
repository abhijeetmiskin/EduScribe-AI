import json
import os

log_path = r"C:\Users\abhij\.gemini\antigravity-ide\brain\39267ab8-edff-416c-8d17-58b8a395844c\.system_generated\logs\transcript.jsonl"
if os.path.exists(log_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                step = data.get("step_index")
                if 2000 <= step <= 2260:
                    source = data.get("source")
                    type_ = data.get("type")
                    if source == "MODEL" and "tool_calls" in data:
                        for tool in data["tool_calls"]:
                            print(f"Step {step}: Tool call: {tool['name']}, args keys: {list(tool['args'].keys())}")
                            if 'CommandLine' in tool['args']:
                                print(f"  Command: {tool['args']['CommandLine']}")
                            if 'TargetFile' in tool['args']:
                                print(f"  File: {tool['args']['TargetFile']}")
            except Exception as e:
                pass
