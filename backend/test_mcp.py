import asyncio
import os
import json
from mcp_server import mcp

async def test_end_to_end():
    username = "torvalds"
    print(f"--- Testing for user: {username} ---")

    # Helper to extract data from MCP tool result
    def get_data(result):
        # If it's a list, it's likely [TextContent(...)]
        if isinstance(result, list) and len(result) > 0:
            item = result[0]
            # Try to get 'text' attribute directly
            if hasattr(item, 'text'):
                content = item.text
            else:
                content = str(item)
            
            try:
                # Try parsing as JSON first
                return json.loads(content)
            except:
                # If not JSON, return the raw text content
                return content
        return result

    # 1. Scrape GitHub
    print("Step 1: Scraping GitHub...")
    github_result = await mcp.call_tool("scrape_github", {"username": username})
    github_data = get_data(github_result)
    
    if isinstance(github_data, dict) and "error" in github_data:
        print(f"Error in scrape_github: {github_data['error']}")
        return

    # 2. Analyze Profile
    print("Step 2: Analyzing Profile with Gemini...")
    analysis_result = await mcp.call_tool("analyze_profile", {"github_data": github_data})
    analysis = get_data(analysis_result)
    
    if isinstance(analysis, dict) and "error" in analysis:
        print(f"Error in analyze_profile: {analysis['error']}")
        return
    
    # 3. Generate HTML Card
    print("Step 3: Generating HTML Card...")
    html_result = await mcp.call_tool("generate_card_html", {
        "username": username,
        "github_data": github_data,
        "analysis": analysis
    })
    html = get_data(html_result)

    # Output requested fields
    print("\n--- Results ---")
    if isinstance(analysis, dict):
        print(f"Card Theme: {analysis.get('card_theme')}")
        print(f"Developer Vibe: {analysis.get('developer_vibe')}")
    else:
        print(f"Analysis result: {analysis}")
    print(f"HTML Length: {len(html) if isinstance(html, str) else 0}")

if __name__ == "__main__":
    asyncio.run(test_end_to_end())
