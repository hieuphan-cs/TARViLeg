import json

transcript_path = r"C:\Users\phant\.gemini\antigravity-ide\brain\d3d062d1-c0c0-449a-9c2f-703d6dd52d47\.system_generated\logs\transcript.jsonl"
with open(transcript_path, "r", encoding="utf-8") as f:
    for i, line in enumerate(f):
        data = json.loads(line)
        content = str(data.get("content", ""))
        for kw in ["timelyrag", "time4", "temprag", "chrono", "time-aware"]:
            if kw in content.lower():
                print(f"Step {data.get('step_index')}, Source: {data.get('source')}, Type: {data.get('type')}, Match: {kw}")
                # print snippet
                idx = content.lower().find(kw)
                snippet = content[max(0, idx - 100): min(len(content), idx + 200)].replace("\n", " ")
                print(f"   Snippet: ... {snippet} ...\n")
                break
