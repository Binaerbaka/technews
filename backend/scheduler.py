import schedule
import time
import threading

from crawler import fetch_news


def job():

    print("=" * 50)
    print("开始抓取")
    print("=" * 50)

    try:
        fetch_news()

    except Exception as e:
        print("抓取失败:", e)


def run_scheduler():

    schedule.every(60).minutes.do(job)

    job()

    while True:

        schedule.run_pending()

        time.sleep(1)


def start():

    t = threading.Thread(
        target=run_scheduler,
        daemon=True
    )

    t.start()

    print("定时任务已启动")