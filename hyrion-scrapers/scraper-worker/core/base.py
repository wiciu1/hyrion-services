from abc import ABC, abstractmethod
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from time import sleep
import json
from config import settings
import re
from config import logger

class BaseScraper(ABC):
    def __init__(self):
        self.driver = None
        self.options = webdriver.ChromeOptions()
        if settings.HEADLESS_MODE:
            self.options.add_argument('--headless')
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--disable-gpu')
        self.options.add_argument('--window-size=1920,1080')

    def start(self):
        """
        Starts chrome webdriver instance
        """
        self.driver = webdriver.Chrome(options=self.options)
        self.driver.implicitly_wait(10)

    def stop(self):
        if self.driver:
            self.driver.quit()

    def scrape(self, max_offers=None):
        self.start()
        offers_urls = self.get_offer_links(max_offers)
        cleaned_data = []

        for offer_url in offers_urls[:max_offers] if max_offers else offers_urls:
            logger.info(f"Extracting data from: {offer_url}")
            extracted_data = self.extract_offer_data(offer_url)
            if extracted_data:
                cleaned = self.cleanup_offer_data(extracted_data, offer_url)
                if cleaned:
                    cleaned_data.append(cleaned)
            else:
                logger.warn(f"[Warning] No data extracted for {offer_url}")

        self.stop()
        return cleaned_data

    def fetch_page(self, url):
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 30).until(
                EC.presence_of_element_located((By.TAG_NAME, 'body'))
            )
            return self.driver.page_source
        except Exception as e:
            logger.error(f"Error fetching page {url}: {e}")
            return None

    def scroll_down(self, step=500):
        current_height = 0
        while True:
            new_height = self.driver.execute_script(
                f"window.scrollTo(0, {current_height}); return document.body.scrollHeight;")
            if new_height == current_height:
                break
            current_height = new_height
            sleep(1.5)

    def wait_for_element(self, selector, by=By.CSS_SELECTOR, timeout=10):
        return WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located((by, selector)))

    def parse_json_ld(self):
        try:
            script = self.wait_for_element('script[type="application/ld+json"]')
            return json.loads(script.get_attribute('textContent'))
        except:
            return None

    def _parse_salary(self, text: str | None) -> tuple[int | None, int | None, str | None, str | None]:
        """
        Parses salary to unified format
        Returns tuple: (min_salary, max_salary, currency, salary_schedule)
        """
        if not text:
            return None, None, None, "monthly"

        clean_text = text.upper().replace("\xa0", " ").strip()

        schedule = "monthly"

        if any(x in clean_text for x in ["/H", "GODZ", "HOUR", "HOURLY"]):
            schedule = "hourly"
        elif any(x in clean_text for x in ["/D", "DAY", "DZIEN", "DAILY"]):
            schedule = "daily"
        elif any(x in clean_text for x in ["/Y", "YEAR", "ROK", "ANNUAL"]):
            schedule = "yearly"

        currency = None
        currencies = ["PLN", "EUR", "USD", "GBP", "CHF"]
        for curr in currencies:
            if curr in clean_text:
                currency = curr
                clean_text = clean_text.replace(curr, "")
                break

        if not currency:
            currency = "PLN"

        clean_text = re.sub(r"[^0-9\-\–]", " ", clean_text)

        parts = []
        if "–" in clean_text:
            parts = clean_text.split("–")
        elif "-" in clean_text:
            parts = clean_text.split("-")
        else:
            parts = [clean_text]

        parsed_numbers = []
        for p in parts:
            try:
                num_str = p.replace(" ", "")
                if num_str:
                    parsed_numbers.append(int(num_str))
            except ValueError:
                pass

        if len(parsed_numbers) == 2:
            return parsed_numbers[0], parsed_numbers[1], currency, schedule

        elif len(parsed_numbers) == 1:

            val = parsed_numbers[0]
            return val, val, currency, schedule

        return None, None, None, "monthly"

    @abstractmethod
    def extract_offer_data(self, offer_url):
        pass

    @abstractmethod
    def cleanup_offer_data(self, offer_data, offer_url):
        pass

    @abstractmethod
    def get_offer_links(self, max_offers=None):
        pass