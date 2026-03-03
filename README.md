# Hyrion Services

This repository contains various backend microservices for the **Hyrion** ecosystem. These services are primarily built with Python and focus on specific, isolated tasks such as data extraction, AI processing, and market statistics.

## Repository Structure

* `/scraper-worker` - An asynchronous job offer scraper.
* `/ai-worker` - *(Planned)* AI-powered service for generating interview questions and analyzing offer text.
* `/stats-worker` - *(Planned)* Data aggregation service for market trends and salary brackets.

---

## Service: Scraper Worker

The Scraper Worker is an independent FastAPI microservice designed to extract, normalize, and forward IT job offers from popular job boards.

### Supported Spiders
Currently, the service includes dedicated web scrapers for:
* **NoFluffJobs**
* **SolidJobs**

### Key Features
* **Dynamic Scraping:** Uses Headless Chrome (Selenium WebDriver) to render JavaScript-heavy job boards.
* **Data Normalization:** Automatically parses raw salary text into unified formats (min, max, currency, schedule) and validates data via Pydantic.
* **Asynchronous Tasks:** Triggered via REST API, the scraping process runs in the background without blocking the application.
* **Webhook Delivery:** Scraped data is dumped into a JSON file and simultaneously POSTed to a central backend ingest URL.
