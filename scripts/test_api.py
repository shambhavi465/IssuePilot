import urllib.request, json

payload = {
    "title": "App crashes when opening settings",
    "body": "Clicking the settings gear icon causes a crash. Stack trace shows NullPointerException in config loader."
}
data = json.dumps(payload).encode()
req = urllib.request.Request(
    "http://localhost:8001/predict",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)
try:
    resp = urllib.request.urlopen(req, timeout=10)
    result = json.loads(resp.read())
    print("type    :", result["issue_type"]["label"], f"({result['issue_type']['confidence']:.0%})")
    print("priority:", result["priority"]["label"], f"({result['priority']['confidence']:.0%})")
    print("category:", result["category"]["label"], f"({result['category']['confidence']:.0%})")
    print("similar :", result["similar_issues"][0]["title"][:60])
    print("top terms:", [t["term"] for t in result["issue_type"]["explanation"][:3]])
    print("SUCCESS")
except Exception as e:
    print("ERROR:", e)
