from apscheduler.schedulers.blocking import BlockingScheduler

from app.workers.daily_index_worker import DailyIndexWorker


scheduler = BlockingScheduler()

worker = DailyIndexWorker()


@scheduler.scheduled_job(
    "cron",
    hour=0,
    minute=10
)
def run_daily():

    print("Running Scheduled Index...")

    worker.run()


print("Scheduler Started")

scheduler.start()