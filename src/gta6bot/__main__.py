"""Linha de comando: python -m gta6bot <comando>."""
import argparse
import logging

from gta6bot import pipeline
from gta6bot.config import get_settings
from gta6bot.storage import Storage

log = logging.getLogger("gta6bot")


def run_scheduler(blocking: bool = True) -> None:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.schedulers.blocking import BlockingScheduler

    settings = get_settings()
    storage = Storage(settings.database_path)
    sched = (BlockingScheduler if blocking else BackgroundScheduler)(timezone=settings.timezone)
    sched.add_job(pipeline.collect, "interval", minutes=30, args=[settings, storage],
                  id="collect")
    for hour, minute in settings.post_time_list:
        sched.add_job(pipeline.post_next, "cron", hour=hour, minute=minute,
                      args=[settings, storage], id=f"post-{hour:02d}{minute:02d}")
    pipeline.collect(settings, storage)  # já coleta ao iniciar
    log.info("Agendador rodando. Posts em %s (%s)", settings.post_times, settings.timezone)
    sched.start()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    parser = argparse.ArgumentParser(prog="gta6bot")
    parser.add_argument("command", choices=["collect", "post", "schedule", "serve", "refresh-token"])
    parser.add_argument("--with-scheduler", action="store_true",
                        help="no comando serve, roda o agendador no mesmo processo")
    args = parser.parse_args()
    settings = get_settings()

    if args.command == "collect":
        pipeline.collect(settings, Storage(settings.database_path))
    elif args.command == "post":
        print(pipeline.post_next(settings, Storage(settings.database_path)))
    elif args.command == "schedule":
        run_scheduler()
    elif args.command == "serve":
        import uvicorn

        if args.with_scheduler:
            run_scheduler(blocking=False)
        uvicorn.run("gta6bot.webhook:create_app", factory=True, host="0.0.0.0", port=8000)
    elif args.command == "refresh-token":
        from gta6bot.instagram import InstagramClient

        print("Novo token (atualize IG_ACCESS_TOKEN no .env):")
        print(InstagramClient(settings).refresh_token())


if __name__ == "__main__":
    main()
