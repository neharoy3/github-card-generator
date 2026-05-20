import os
import json
import requests
import logging
from collections import Counter
from mcp.server.fastmcp import FastMCP
import google.generativeai as genai
from dotenv import load_dotenv

# Setup logging
logging.basicConfig(
    filename='mcp_debug.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("mcp_server")

load_dotenv()

# Initialize FastMCP
mcp = FastMCP("GitHubDevCard")

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

@mcp.tool()
async def scrape_github(username: str) -> dict:
    """
    Calls the GitHub REST API.
    """
    logger.info(f"Tool called: scrape_github for {username}")
    headers = {"Accept": "application/vnd.github.v3+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"token {token}"

    try:
        # Fetch User Profile
        user_url = f"https://api.github.com/users/{username}"
        user_res = requests.get(user_url, headers=headers)
        if user_res.status_code != 200:
            logger.error(f"GitHub API Error: {user_res.status_code}")
            return {"error": f"Failed to fetch user {username}: {user_res.status_code}"}
        
        user_data = user_res.json()

        # Fetch Repos
        repos_url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=100"
        repos_res = requests.get(repos_url, headers=headers)
        repos_data = repos_res.json() if repos_res.status_code == 200 else []

        # Process Repos
        top_repos = sorted(repos_data, key=lambda x: x.get("stargazers_count", 0), reverse=True)[:6]
        processed_repos = []
        languages = []
        
        for r in top_repos:
            processed_repos.append({
                "name": r.get("name"),
                "stars": r.get("stargazers_count"),
                "language": r.get("language"),
                "description": r.get("description")
            })
        
        for r in repos_data:
            if r.get("language"):
                languages.append(r.get("language"))
        
        most_used_languages = [lang for lang, count in Counter(languages).most_common(5)]

        result = {
            "username": username,
            "name": user_data.get("name") or username,
            "avatar_url": user_data.get("avatar_url"),
            "bio": user_data.get("bio"),
            "location": user_data.get("location"),
            "public_repos": user_data.get("public_repos"),
            "followers": user_data.get("followers"),
            "top_repos": processed_repos,
            "most_used_languages": most_used_languages
        }
        logger.info(f"scrape_github successful for {username}")
        return result
    except Exception as e:
        logger.exception(f"Error in scrape_github for {username}")
        return {"error": str(e)}

@mcp.tool()
async def analyze_profile(github_data: dict) -> dict:
    """
    Calls Gemini to analyze the profile.
    """
    logger.info("Tool called: analyze_profile")
    prompt = f"""
    Analyze this GitHub profile and return a JSON object.
    Data: {json.dumps(github_data)}

    Expected JSON structure:
    {{
        "developer_vibe": "1 sentence personality",
        "top_skills": ["skill1", "skill2", "skill3"],
        "fun_fact": "something clever inferred from their repos",
        "card_theme": "hacker" | "builder" | "researcher" | "designer" | "open-source-hero"
    }}
    """
    
    try:
        # Expanded model list to bypass quota limits
        model_names = [
            "gemini-1.5-flash", 
            "gemini-2.0-flash", 
            "gemini-2.5-flash", 
            "gemini-1.5-flash-latest",
            "gemini-1.5-pro"
        ]
        response = None
        for m_name in model_names:
            try:
                logger.info(f"Attempting analysis with model: {m_name}")
                model = genai.GenerativeModel(m_name)
                response = model.generate_content(prompt)
                if response:
                    break
            except Exception as inner_e:
                logger.warning(f"Model {m_name} failed or quota exceeded: {inner_e}")
                continue
        
        if not response:
            raise Exception("All Gemini models exhausted or failed.")

        text = response.text
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]
        
        res = json.loads(text.strip())
        logger.info("analyze_profile successful")
        return res
    except Exception as e:
        logger.error(f"Gemini Analysis Error (Final): {e}")
        # Dynamic fallback to prevent repetition
        vibes = [
            "A code-crafting wizard known for elegant solutions.",
            "A digital architect building the future of open source.",
            "A relentless debugger who leaves no stone unturned.",
            "A visionary developer merging creativity with clean code.",
            "A legendary developer who lets the code speak for itself."
        ]
        import random
        return {
            "developer_vibe": random.choice(vibes),
            "top_skills": github_data.get("most_used_languages", ["Coding"])[:3],
            "fun_fact": "This profile analysis is currently in 'stealth mode' due to high demand.",
            "card_theme": random.choice(["hacker", "builder", "open-source-hero"])
        }

@mcp.tool()
async def generate_card_html(username: str, github_data: dict, analysis: dict) -> str:
    """
    Generates a self-contained HTML string.
    """
    logger.info(f"Tool called: generate_card_html for {username}")
    theme = analysis.get("card_theme", "builder")
    themes = {
        "hacker": {"bg": "bg-slate-900", "text": "text-green-400", "accent": "border-green-500"},
        "builder": {"bg": "bg-blue-50", "text": "text-blue-900", "accent": "border-blue-500"},
        "researcher": {"bg": "bg-purple-50", "text": "text-purple-900", "accent": "border-purple-500"},
        "designer": {"bg": "bg-rose-50", "text": "text-rose-900", "accent": "border-rose-500"},
        "open-source-hero": {"bg": "bg-amber-50", "text": "text-amber-900", "accent": "border-amber-500"}
    }
    t = themes.get(theme, themes["builder"])

    skills_html = "".join([f'<span class="px-2 py-1 rounded-full text-xs font-bold {t["bg"]} {t["text"]} border {t["accent"]} mr-2">{s}</span>' for s in analysis.get("top_skills", [])])
    
    repos_html = "".join([
        f'<div class="mb-2 p-2 border rounded {t["accent"]}">'
        f'<div class="font-bold text-sm">{r["name"]} ⭐ {r["stars"]}</div>'
        f'<div class="text-xs opacity-75">{r["description"] or "No description"}</div>'
        f'</div>' for r in github_data.get("top_repos", [])[:3]
    ])

    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            body {{ background-color: #0d1117; color: white; margin: 0; padding: 0; }}
        </style>
    </head>
    <body class="flex items-center justify-center min-h-screen">
        <div class="w-96 p-6 rounded-2xl shadow-2xl border-2 {t["bg"]} {t["text"]} {t["accent"]}">
            <div class="flex items-center mb-4">
                <img src="{github_data.get("avatar_url")}" class="w-20 h-20 rounded-full border-2 {t["accent"]} mr-4">
                <div>
                    <h2 class="text-xl font-bold">{github_data.get("name")}</h2>
                    <p class="text-sm opacity-80">@{username}</p>
                </div>
            </div>
            <p class="text-sm italic mb-4">"{analysis.get("developer_vibe")}"</p>
            <div class="mb-4">{skills_html}</div>
            <div class="grid grid-cols-2 gap-4 mb-4 text-center">
                <div class="p-2 border rounded {t["accent"]}">
                    <div class="text-lg font-bold">{github_data.get("public_repos")}</div>
                    <div class="text-xs uppercase">Repos</div>
                </div>
                <div class="p-2 border rounded {t["accent"]}">
                    <div class="text-lg font-bold">{github_data.get("followers")}</div>
                    <div class="text-xs uppercase">Followers</div>
                </div>
            </div>
            <div class="mt-4">
                <h3 class="text-sm font-bold uppercase mb-2">Top Projects</h3>
                {repos_html}
            </div>
            <div class="mt-4 text-[10px] opacity-50 text-right italic">
                {analysis.get("fun_fact")}
            </div>
        </div>
    </body>
    </html>
    """
    logger.info(f"generate_card_html successful for {username}")
    return html

@mcp.tool()
async def save_card(username: str, html: str) -> str:
    """
    Legacy compatibility hook for callers that still expect a save step.

    Card persistence is disabled, so this does not write to disk.
    """
    logger.info(f"Tool called: save_card for {username}")
    logger.info("Card persistence disabled; returning generated HTML without writing to disk")
    return f"/card/{username}"


async def build_card(username: str) -> dict:
    """
    Build a card end-to-end without persisting it to disk.
    """
    github_data = await scrape_github(username)
    if isinstance(github_data, dict) and "error" in github_data:
        return github_data

    analysis = await analyze_profile(github_data)
    if isinstance(analysis, dict) and "error" in analysis:
        return analysis

    html = await generate_card_html(username, github_data, analysis)
    return {
        "github_data": github_data,
        "analysis": analysis,
        "html": html,
    }

if __name__ == "__main__":
    mcp.run()
