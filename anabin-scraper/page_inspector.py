import asyncio
from playwright.async_api import async_playwright
import time

async def inspect_page():
    print("Starting Page Inspector...")
    async with async_playwright() as p:
        # Launch browser (headless=False so you can see it)
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()

        print("Navigating to Anabin...")
        await page.goto("https://anabin.kmk.org/db/institutionen")
        
        print("\n--- INSTRUCTIONS ---")
        print("1. The browser is now open.")
        print("2. Please manually inspect the elements.")
        print("3. Look for:")
        print("   - Country dropdown selector")
        print("   - Table results selector")
        print("   - Pagination controls")
        print("   - Status column (H+, H-, etc)")
        print("\nWaiting 60 seconds for you to inspect...")
        
        # In a real collaborative session, we might prefer input() to wait indefinitely
        # But for this script, we'll wait a bit then dump some obvious candidates
        await asyncio.sleep(5) 
        
        print("\n--- AUTOMATED DISCOVERY ATTEMPT ---")
        
        # Attempt to find common elements
        selects = await page.query_selector_all("select")
        print(f"Found {len(selects)} <select> elements.")
        
        inputs = await page.query_selector_all("input")
        print(f"Found {len(inputs)} <input> elements.")
        
        tables = await page.query_selector_all("table")
        print(f"Found {len(tables)} <table> elements.")
        
        # Check for frames/iframes since old government sites love them
        frames = page.frames
        print(f"Found {len(frames)} frames.")
        
        for i, frame in enumerate(frames):
            print(f"Frame {i}: {frame.name} - {frame.url}")
            try:
                # Try to find institution search form inside frames
                forms = await frame.query_selector_all("form")
                if forms:
                    print(f"  -> Found {len(forms)} forms in frame {i}")
            except:
                pass

        print("\n--- CLOSING IN 30 SECONDS ---")
        await asyncio.sleep(30)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_page())
