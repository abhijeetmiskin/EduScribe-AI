import json
import os

log_path = r"C:\Users\abhij\.gemini\antigravity-ide\brain\39267ab8-edff-416c-8d17-58b8a395844c\.system_generated\logs\transcript.jsonl"
if os.path.exists(log_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line, strict=False)
                step = data.get("step_index")
                if step == 1964:
                    for tool in data.get("tool_calls", []):
                        args = tool['args']
                        chunks = args.get('ReplacementChunks', [])
                        if isinstance(chunks, str):
                            chunks = json.loads(chunks, strict=False)
                        for c_idx, chunk in enumerate(chunks):
                            print(f"=== Chunk {c_idx+1} ===")
                            print("TargetContent:")
                            print(chunk.get('TargetContent'))
                            print("ReplacementContent:")
                            print(chunk.get('ReplacementContent'))
            except Exception as e:
                print("Error:", e)
else:
    print("Log file not found")
