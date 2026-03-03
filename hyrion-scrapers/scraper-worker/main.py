from core.scraper_manager import ScraperManager
from fastapi import FastAPI, BackgroundTasks, HTTPException
from pydantic import BaseModel
from config import logger
app = FastAPI(title = "HexaJobs Scraper Worker")
manager = ScraperManager()

class ScraperRequest(BaseModel):
    max_offers: int = 100 # per site

def background_running_task(limit: int):
    """ Doesn't block API (background task)"""
    logger.info(f"Starting background task (limit: {limit}")

    try:
        offers = manager.scrape_all(max_offers_per_site=limit)
        manager.send_to_backend(offers)
        logger.info("Success")
    except Exception as e:
        logger.error(f"Critical error: {str(e)}")

@app.post('/trigger-scrape')
async def trigger_scrape(request: ScraperRequest, background_tasks: BackgroundTasks):
    """Backend (Spring Boot) endpoint"""
    background_tasks.add_task(background_running_task, limit=request.max_offers)
    return {
        "status": "accepted",
        "message": "Scraping in the background"
    }
@app.get("/health")
def health_check():
    return {"status": "ok", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)