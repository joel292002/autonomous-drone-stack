import json
import os
from openai import OpenAI

MISSION_FILE = "/home/joel_justin/ros2_ws/missions/square.json"

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com/v1"
)

SYSTEM_PROMPT = """
You are a drone mission planner.

Your job is to convert human instructions into a STRICT JSON mission.

Rules:
- Output JSON ONLY
- No explanations
- No markdown
- No extra text
- Follow the user's explicit intent

Allowed patterns:
- square (requires: altitude, size)
- line (requires: altitude, length)
- triangle (requires: altitude, size)
- circle (requires: altitude, radius, points)

Constraints:
- altitude: 1–10 meters
- size/length/radius: 1–10 meters
- points: 6–36

Intent rules:
- If the user explicitly mentions a pattern (e.g. "circle"), you MUST use that pattern.
- If a required parameter is missing, infer a reasonable SAFE default.
- Do NOT change the pattern unless the request is impossible.
"""

def request_mission(text):
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text}
        ],
        temperature=0.2
    )

    return json.loads(response.choices[0].message.content)


if __name__ == "__main__":
    command = input("Mission command: ")

    try:
        mission = request_mission(command)

        with open(MISSION_FILE, "w") as f:
            json.dump(mission, f, indent=2)

        print("Mission written:")
        print(json.dumps(mission, indent=2))

    except Exception as e:
        print("LLM mission generation failed:", e)
