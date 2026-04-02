from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger
from src.pipeline.crypto_pipeline import run_coins_pipeline, run_history_pipeline
from src.logger import get_logger

logger = get_logger("scheduler")

scheduler = BackgroundScheduler()

def job_coins():
    logger.info("Scheduler: ejecutando pipeline de coins...")
    result = run_coins_pipeline(limit=20)
    if result.success:
        logger.info(f"Scheduler: pipeline de coins completado en {result.duration_seconds:.2f}s")
    else:
        logger.error("Scheduler: pipeline de coins falló")

def job_history():
    logger.info("Scheduler: ejecutando pipeline histórico...")
    result = run_history_pipeline(["bitcoin", "ethereum", "solana"])
    if result.success:
        logger.info(f"Scheduler: pipeline histórico completado en {result.duration_seconds:.2f}s")
    else:
        logger.error("Scheduler: pipeline histórico falló")

def start_scheduler():
    # Coins cada 1 hora
    scheduler.add_job(
        job_coins,
        trigger=IntervalTrigger(hours=1),
        id="coins_pipeline",
        name="Pipeline de coins cada hora",
        replace_existing=True
    )

    # Historial cada día a las 00:00
    scheduler.add_job(
        job_history,
        trigger=CronTrigger(hour=0, minute=0),
        id="history_pipeline",
        name="Pipeline histórico diario",
        replace_existing=True
    )

    scheduler.start()
    logger.info("Scheduler iniciado — coins cada 1h, historial cada 24h")

def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler detenido")

def get_jobs_status():
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            "id": job.id,
            "name": job.name,
            "next_run": job.next_run_time.isoformat() if job.next_run_time else None
        })
    return jobs