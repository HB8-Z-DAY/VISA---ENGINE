import asyncio
import logging
import os
import random
import time
import csv
import math
from datetime import datetime
from typing import List, Dict, Optional, Set

from playwright.async_api import async_playwright
from supabase import create_client, Client
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

load_dotenv()

# Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
BATCH_SIZE = 500
PAGE_LOAD_TIMEOUT = 120000 
RETRY_ATTEMPTS = 3

# User provided list (Target list)
COUNTRIES_LIST = [
    "Afghanistan", "Ägypten", "Albanien", "Algerien", "Angola", "Antigua and Barbuda",
    "Argentinien", "Armenien", "Aserbaidschan", "Äthiopien", "Australien", "Bahrain",
    "Bangladesch", "Belarus", "Belgien", "Belize", "Benin", "Bolivien",
    "Bosnien und Herzegowina", "Botsuana", "Brasilien", "Brunei Darussalam", "Bulgarien",
    "Burkina Faso", "Burundi", "Cayman Islands", "Chile", "China", "Costa Rica",
    "Côte d'Ivoire", "Dänemark", "Dominikanische Republik", "Dschibuti", "Ecuador",
    "El Salvador", "Eritrea", "Estland", "Fidschi", "Finnland", "Frankreich", "Gabun",
    "Gambia", "Georgien", "Ghana", "Griechenland", "Grönland", "Großbritannien",
    "Guatemala", "Guinea", "Guinea-Bissau", "Honduras", "Hongkong - VR China", "Indien",
    "Indonesien", "Irak", "Iran", "Irland", "Island", "Israel", "Italien", "Jamaika",
    "Japan", "Jemen", "Jordanien", "Kambodscha", "Kamerun", "Kanada", "Kap Verde",
    "Kasachstan", "Katar", "Kenia", "Kirgisistan", "Kolumbien", "Kongo",
    "Kongo, Demokratische Republik", "Korea (Demokratische Volksrepublik)",
    "Korea (Republik)", "Kosovo", "Kroatien", "Kuba", "Kuwait", "Laos", "Lettland",
    "Libanon", "Liberia", "Libyen", "Liechtenstein", "Litauen", "Luxemburg",
    "Macau - VR China", "Madagaskar", "Malawi", "Malaysia", "Mali", "Malta", "Marokko",
    "Mauretanien", "Mauritius", "Mexiko", "Moldau", "Monaco", "Mongolei", "Montenegro",
    "Mosambik", "Myanmar", "Namibia", "Nepal", "Neuseeland", "Nicaragua", "Niederlande",
    "Niger", "Nigeria", "Nordmazedonien", "Norwegen", "Oman", "Österreich", "Osttimor",
    "Pakistan", "Palästina (Autonomiegebiete)", "Panama", "Papua Neuguinea", "Paraguay",
    "Peru", "Philippinen", "Polen", "Portugal", "Ruanda", "Rumänien",
    "Russische Föderation", "Sambia", "Samoa", "San Marino", "Saudi-Arabien", "Schweden",
    "Schweiz", "Senegal", "Serbien", "Seychellen", "Sierra Leone", "Simbabwe", "Singapur",
    "Slowakei", "Slowenien", "Somalia", "Spanien", "Sri Lanka", "St. Kitts and Nevis",
    "St. Lucia", "Südafrika", "Sudan", "Südsudan", "Syrien", "Tadschikistan", "Taiwan",
    "Tansania", "Thailand", "Togo", "Tschad", "Tschechien", "Tunesien", "Türkei",
    "Turkmenistan", "Turks and Caicos Islands", "Uganda", "Ukraine", "Ungarn", "Uruguay",
    "USA", "Usbekistan", "Vatikanstadt", "Venezuela", "Vereinigte Arabische Emirate",
    "Vietnam", "Zentralafrikanische Republik", "Zypern (Nord)", "Zypern (Republik)"
]

def get_existing_countries() -> Set[str]:
    """Reads the CSV backup to find already completed countries."""
    existing = set()
    if os.path.exists("anabin_backup.csv"):
        try:
            with open("anabin_backup.csv", "r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    if row and row.get("country"):
                        existing.add(row["country"])
        except Exception as e:
            logger.warning(f"Could not read backup file: {e}")
    return existing

class SingleCountryScraper:
    def __init__(self, country_name):
        self.country_name = country_name
        self.supabase: Optional[Client] = None
        self.records_buffer = []

        if SUPABASE_URL and SUPABASE_KEY and "your-project" not in SUPABASE_URL:
            try:
                self.supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
            except Exception as e:
                logger.error(f"DB Init Error: {e}")

    async def save_batch(self):
        if not self.records_buffer:
            return
            
        try:
            csv_file = "anabin_backup.csv"
            file_exists = os.path.isfile(csv_file)
            
            with open(csv_file, mode='a', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=["name", "country", "city", "status", "institution_type", "scraped_at"])
                if not file_exists:
                    writer.writeheader()
                writer.writerows(self.records_buffer)
            logger.info(f"Buffered {len(self.records_buffer)} records to CSV")
        except Exception as e:
            logger.error(f"CSV Save Error: {e}")
        
        if self.supabase:
            try:
                unique_records = {}
                for rec in self.records_buffer:
                    key = (rec["name"], rec["country"], rec["city"])
                    unique_records[key] = rec
                
                deduped = list(unique_records.values())
                
                self.supabase.table("institutions").upsert(
                    deduped, 
                    on_conflict="name,country,city"
                ).execute()
                logger.info(f"Saved {len(deduped)} records to Supabase")
            except Exception as e:
                logger.error(f"DB Save Error: {e}")
        
        self.records_buffer = []

    async def run(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = await context.new_page()
            
            try:
                logger.info(f"[{self.country_name}] Starting isolation scrape...")
                await page.goto("https://anabin.kmk.org/db/institutionen", timeout=PAGE_LOAD_TIMEOUT)
                await page.wait_for_timeout(2000)

                await page.wait_for_selector("#searchCountriesInput", state="visible", timeout=30000)
                await page.click("#searchCountriesInput", force=True)
                
                try:
                    await page.wait_for_selector("#filteredCountriesList a", state="visible", timeout=10000)
                except:
                    await page.click("#searchCountriesInput", force=True)
                    await page.wait_for_selector("#filteredCountriesList a", state="visible", timeout=30000)

                available_options = await page.eval_on_selector_all(
                    "#filteredCountriesList a", 
                    "elements => elements.map(e => e.innerText.trim())"
                )
                
                target_map = {opt.lower(): opt for opt in available_options}
                search_key = self.country_name.lower()
                
                if search_key == "usa" and "vereinigte staaten" in target_map:
                    exact_match = target_map["vereinigte staaten"]
                elif search_key in target_map:
                    exact_match = target_map[search_key]
                else:
                    await page.fill("#searchCountriesInput", self.country_name)
                    await page.wait_for_timeout(1000)
                    filtered_options = await page.eval_on_selector_all(
                        "#filteredCountriesList a", 
                        "elements => elements.filter(e => e.offsetParent !== null).map(e => e.innerText.trim())"
                    )
                    exact_match = filtered_options[0] if filtered_options else None

                if exact_match:
                    logger.info(f"[{self.country_name}] Found match: '{exact_match}'")
                    await page.get_by_text(exact_match, exact=True).click(force=True)
                    await page.wait_for_timeout(2000)
                else:
                    logger.error(f"[{self.country_name}] NOT FOUND. Skipping.")
                    return

                try:
                    limit_selector = "select.limit-select"
                    await page.wait_for_selector(limit_selector, timeout=10000)
                    await page.select_option(limit_selector, "100")
                    await page.wait_for_timeout(5000)
                except Exception as e:
                    logger.warning(f"[{self.country_name}] Page size default used.")

                # Extract total results count from "Ergebnisse: 570" element
                total_results = 0
                max_pages = 1
                try:
                    await page.wait_for_selector("div.total-results p", timeout=10000)
                    results_text = await page.locator("div.total-results p").first.inner_text()
                    # Parse "Ergebnisse 570" or "Ergebnisse: 1,177" (German uses commas as thousand separators)
                    count_str = results_text.split()[-1].replace(',', '')  # Remove commas: "1,177" → "1177"
                    total_results = int(count_str)
                    max_pages = math.ceil(total_results / 100)
                    logger.info(f"[{self.country_name}] Total results: {total_results}, Pages to scrape: {max_pages}")
                except Exception as e:
                    logger.error(f"[{self.country_name}] CRITICAL - Could not extract result count. SKIPPING country to prevent duplicates. Error: {e}")
                    return  # Skip this country entirely

                for page_num in range(1, max_pages + 1):
                    # Navigate to page (skip for page 1 - already loaded)
                    if page_num > 1:
                        try:
                            # Click numbered page button directly
                            page_button_selector = f'button.p-pagination__link:has-text("{page_num}")'
                            await page.click(page_button_selector, timeout=10000)
                            logger.info(f"[{self.country_name}] Clicked page {page_num} button")

                            # CRITICAL: Wait for table to reload with new data
                            await page.wait_for_timeout(3000)
                            await page.wait_for_selector("table tbody tr", timeout=30000)
                        except Exception as e:
                            logger.warning(f"[{self.country_name}] Could not navigate to page {page_num}: {e}")
                            break

                    await page.wait_for_selector("table tbody tr", timeout=30000)
                    rows = await page.query_selector_all("table tbody tr")

                    if not rows:
                        break

                    current_batch = []

                    for i, row in enumerate(rows):
                        cols = await row.query_selector_all("td")
                        if len(cols) >= 5:
                            try:
                                name = (await cols[0].inner_text()).strip().replace('\n', ' ')
                                city = (await cols[2].inner_text()).strip().replace('\n', ' ')
                                inst_type = (await cols[3].inner_text()).strip().replace('\n', ' ')
                                status = (await cols[4].inner_text()).strip().replace('\n', ' ')
                                # Fix: Need at least 6 columns to safely access cols[5]
                                if len(cols) >= 6:
                                    ctry = (await cols[5].inner_text()).strip().replace('\n', ' ')
                                else:
                                    ctry = self.country_name
                                
                                record = {
                                    "name": name,
                                    "country": ctry,
                                    "city": city,
                                    "status": status,
                                    "institution_type": inst_type,
                                    "scraped_at": datetime.now().isoformat()
                                }
                                current_batch.append(record)
                            except:
                                pass

                    self.records_buffer.extend(current_batch)
                    logger.info(f"[{self.country_name}] Scraped page {page_num} ({len(current_batch)} records)")

                    if len(self.records_buffer) >= BATCH_SIZE:
                        await self.save_batch()
                
                await self.save_batch()
                logger.info(f"[{self.country_name}] COMPLETE. Total records scraped: {len(self.records_buffer)} across {page_num} pages (expected {total_results} results)")
                
            except Exception as e:
                logger.error(f"[{self.country_name}] CRASHED: {e}")
                raise e
            finally:
                await browser.close()

async def main():
    logger.info(f"Starting job for {len(COUNTRIES_LIST)} countries")
    existing_countries = get_existing_countries()
    logger.info(f"Found {len(existing_countries)} countries already in backup. SKIPPING THEM.")

    for i, country in enumerate(COUNTRIES_LIST):
        if country in existing_countries:
            logger.info(f"Skipping {country} (already in backup)")
            continue

        logger.info(f"--- Processing {i+1}/{len(COUNTRIES_LIST)}: {country} ---")
        
        for attempt in range(RETRY_ATTEMPTS):
            try:
                scraper = SingleCountryScraper(country)
                await scraper.run()
                break
            except Exception as e:
                if attempt < RETRY_ATTEMPTS - 1:
                    logger.warning(f"Attempt {attempt+1}/{RETRY_ATTEMPTS} for {country} failed. Retrying...")
                    await asyncio.sleep(10) # Longer wait between retries
                else:
                    logger.error(f"Attempt {attempt+1}/{RETRY_ATTEMPTS} for {country} failed.")
        else:
            logger.error(f"FAILED {country} after {RETRY_ATTEMPTS} attempts.")
            
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())
