from apscheduler.schedulers.background import BackgroundScheduler
from crawler.source_monitor import crawl_all_sources

scheduler = BackgroundScheduler()

def start():
    """Start the nightly crawler and heuristic pre-fetch scheduler."""
    interval_hours = int(os.getenv("CRAWLER_INTERVAL_HOURS", 24))
    scheduler.add_job(crawl_all_sources, "interval", hours=interval_hours, id="crawler")
    scheduler.start()
    print(f"Scheduler started — crawler runs every {interval_hours}h")

if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    start()
    # Keep alive
    import time
    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        scheduler.shutdown()
