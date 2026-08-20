import os
import requests
from google import genai

# Fetch environment variables from GitHub Actions
github_token = os.environ["GITHUB_TOKEN"]
repo = os.environ["GITHUB_REPOSITORY"]
pr_number = os.environ["PR_NUMBER"]
gemini_key = os.environ["GEMINI_API_KEY"]

# 1. Fetch the Pull Request Diff from GitHub API
headers = {"Authorization": f"Bearer {github_token}", "Accept": "application/vnd.github.v3.diff"}
diff_url = f"https://github.com{repo}/pulls/{pr_number}"
diff_response = requests.get(diff_url, headers=headers)
pr_diff = diff_response.text[:8000] # Cap to avoid prompt token bloating

# 2. Send the Diff to Gemini for Code Review
client = genai.Client(api_key=gemini_key)
prompt = f"You are an expert code reviewer. Review this git diff for bugs, performance issues, or security flaws. Keep it short and actionable:\n\n{pr_diff}"
response = client.models.generate_content(model='gemini-2.5-flash', contents=prompt)
ai_review = response.text

# 3. Post the AI Review back to the GitHub PR as a comment
comment_url = f"https://github.com{repo}/issues/{pr_number}/comments"
comment_headers = {"Authorization": f"Bearer {github_token}", "Accept": "application/vnd.github.v3+json"}
requests.post(comment_url, headers=comment_headers, json={"body": f"### 🤖 GenAI Code Review\n\n{ai_review}"})
