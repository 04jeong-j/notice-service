from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from app.config import Config
from app.services import CrawlerService
from app.services.notification_service import NotificationService

scheduler = BackgroundScheduler()


def _run_with_app_context(app, func):
    """APScheduler 백그라운드 스레드에서 Flask DB 접근을 위해 app context 보장"""
    def job():
        with app.app_context():
            func()
    return job


def schedule_crawler(app):
    """백그라운드에서 정기적으로 크롤링 및 실패 알림 재시도 수행"""
    interval_seconds = Config.CRAWLER_INTERVAL

    scheduler.add_job(
        func=_run_with_app_context(app, CrawlerService.crawl_and_notify),
        trigger='interval',
        seconds=interval_seconds,
        next_run_time=datetime.now(),
        id='notice_crawler',
        name='Notice Crawler',
        replace_existing=True
    )

    scheduler.add_job(
        func=_run_with_app_context(app, NotificationService.retry_failed_notifications),
        trigger='interval',
        seconds=interval_seconds,
        id='notification_retry',
        name='Notification Retry',
        replace_existing=True
    )

    if not scheduler.running:
        scheduler.start()
        print(f"Crawler scheduler started (interval: {interval_seconds}s, initial crawl on startup)")
        print("Notification retry scheduler started")

def stop_scheduler():
    """스케줄러 종료"""
    if scheduler.running:
        scheduler.shutdown()
        print("Crawler scheduler stopped")
