import json
from ai_layer.agent import CodeReviewAgent

agent = CodeReviewAgent()

test_pr_context = {
    "title": "Test PR for AI Code Reviewer",
    "description": "Testing Claude AI code review.",
    "files": [
        {
            "filename": "example.py",
            "status": "added",
            "additions": 3,
            "deletions": 0,
            "patch": """@@ -0,0 +1,3 @@
+password = "admin123"
kilj
+def login():
+    return True
"""
        }
    ],
}

result = agent.review_pull_request(test_pr_context)

print("\n========== AI CODE REVIEW ==========\n")
print("Status:", result["status"])
print("Summary:", result["summary"])
print("Issues:")

for issue in result["issues"]:
    print(json.dumps(issue, indent=2))
print("\n====================================\n")
