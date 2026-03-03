from config import logger, settings
from models import JobOfferDto
from spiders.nofluffjobs_parser import NFJScraper
from spiders.solidjobs_parser import SJScraper
import requests
from datetime import datetime
import json
class ScraperManager:
    def __init__(self):
        self.scrapers = [
            NFJScraper(),
            # JJITScraper(),
            SJScraper()
        ]

    def scrape_all(self, max_offers_per_site=10):
        all_offers = []
        for scraper in self.scrapers:
            try:
                scraper_name = scraper.__class__.__name__
                logger.info(f"Running scraper: {scraper_name}")

                offers = scraper.scrape(max_offers_per_site)
                all_offers.extend(offers)

            except Exception as e:
                logger.error(f"Error in {scraper.__class__.__name__}: {e}")
                continue
        return all_offers

    def send_to_backend(self, offers: list[JobOfferDto]):
        if not offers:
            return

        payload = [offer.model_dump(mode="json") for offer in offers]

        filename = f"offers_dump_{datetime.now().strftime('%H%M%S')}.json"
        try:
            with open(filename, "w", encoding='utf-8') as f:
                json.dump(payload, f, ensure_ascii=False, indent=4)

            response = requests.post(settings.BACKEND_URL, json=payload)
            if response.status_code == 200:
                logger.info(f"Successfully sent {len(offers)} offers to backend")
            else:
                logger.info(f"Failed to send {len(offers)} offers to backend")
        except Exception as e:
            logger.error(f"Exception: Failed to send {len(offers)} offers to backend: {e}")


