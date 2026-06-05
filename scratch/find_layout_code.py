import json
import os

log_path = r"C:\Users\abhij\.gemini\antigravity-ide\brain\39267ab8-edff-416c-8d17-58b8a395844c\.system_generated\logs\transcript.jsonl"
if os.path.exists(log_path):
    with open(log_path, 'r', encoding='utf-8') as f:
        for idx, line in enumerate(f):
            try:
                data = json.loads(line)
                step = data.get("step_index")
                source = data.get("source")
                if source == "MODEL" and "tool_calls" in data:
                    for tool in data["tool_calls"]:
                        args = tool['args']
                        args_str = json.dumps(args)
                        if 'static/index.html' in args_str or 'index.html' in args_str:
                            if 'dash-top-grid' in args_str or 'info-sidebar' in args_str:
                                print(f"=== STEP {step} Tool: {tool['name']} ===")
                                if 'Instruction' in args:
                                    print("Instruction:", args['Instruction'])
                                if 'TargetContent' in args:
                                    print("TargetContent:", args['TargetContent'][:100] + "...")
                                if 'ReplacementContent' in args:
                                    print("ReplacementContent:", args['ReplacementContent'][:300] + "...")
            except Exception as e:
                pass
else:
    print("Log file not found")
