import asyncio
import json
from mcp_server import build_card

async def test_end_to_end_direct():
    username = "torvalds"
    print(f"--- Testing for user: {username} (Direct Call) ---")

    # Build card without writing to disk
    print("Step 1: Building Card...")
    card = await build_card(username)

    if isinstance(card, dict) and "error" in card:
        print(f"Error building card: {card['error']}")
        return

    # Output requested fields
    print("\n--- Results ---")
    analysis = card.get("analysis", {}) if isinstance(card, dict) else {}
    print(f"Card Theme: {analysis.get('card_theme')}")
    print(f"Developer Vibe: {analysis.get('developer_vibe')}")
    print(f"HTML Length: {len(card.get('html', '')) if isinstance(card, dict) else 0}")

if __name__ == "__main__":
    asyncio.run(test_end_to_end_direct())
