from dotenv import load_dotenv
import os
from mcp.server.fastmcp import FastMCP
import requests

load_dotenv()

mcp = FastMCP("Jira ticket downloader")

jira_email = os.getenv("JIRA_EMAIL")
jira_token = os.getenv("JIRA_API_TOKEN")
jira_domain = os.getenv("JIRA_DOMAIN")
# model_name = os.getenv("MODEL_NAME")

@mcp.tool()
def fetch_jira(issue_key: str):
    response = requests.get(
        f"https://{jira_domain}/rest/api/3/issue/{issue_key}",
        auth=(jira_email, jira_token),
        headers={"Accept": "application/json"},
    )

    if response.status_code == 404:
        return {
            "error": "Jira ticket not found",
            "issue_key": issue_key,
        }

    response.raise_for_status()

    issue = response.json()

    return {
        "summary": issue["fields"]["summary"],
        "description": issue["fields"].get("description").get("content"),
    }

# def analyze_jira_ticket(issue_key: str):
    """Read a Jira ticket and summarize it"""

    issue = fetch_jira(issue_key)

    print(f"Fetch Jira issue successfully: {issue_key}")

    prompt = f"""
    Analyze this Jira ticket.

    Return JSON with:
    - summary
    - description
    - acceptance_criteria
    - design
    - api

    {issue}
    """

    print(f"Prompting to LLM")

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": model_name,
            "prompt": prompt,
            "stream": False,
        },
    )

    return response.json()["response"]

def main():
    # Initialize and run the mcp server
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
