import logging
from typing import Callable

from apscheduler.schedulers.background import BackgroundScheduler

logger = logging.getLogger(__name__)

_JOB_ID = "trump_analysis_job"
_DEFAULT_INTERVAL_MINUTES = 30


class SchedulerService:
    """Singleton background scheduler for automatic analysis polling.

    Wraps APScheduler's ``BackgroundScheduler`` and ensures only one instance
    ever exists per process. The job function is injected at ``start()`` time,
    keeping this service decoupled from the use case layer.

    Usage::

        scheduler = SchedulerService()
        scheduler.start(job_fn=use_case.execute, interval_minutes=30)
        ...
        scheduler.stop()
    """

    _instance: "SchedulerService | None" = None

    def __new__(cls) -> "SchedulerService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        if not hasattr(self, "_initialized"):
            self._scheduler = BackgroundScheduler(timezone="UTC")
            self._initialized = True

    def start(
        self,
        job_fn: Callable[[], None],
        interval_minutes: int = _DEFAULT_INTERVAL_MINUTES,
    ) -> None:
        """Schedule ``job_fn`` to run every ``interval_minutes`` minutes.

        Safe to call multiple times — replaces any existing job.

        Args:
            job_fn: The callable to execute on each tick (e.g. use_case.execute).
            interval_minutes: Polling frequency in minutes.
        """
        self._scheduler.add_job(
            func=job_fn,
            trigger="interval",
            minutes=interval_minutes,
            id=_JOB_ID,
            replace_existing=True,
        )
        if not self._scheduler.running:
            self._scheduler.start()
            logger.info(
                "Scheduler started. Analysis will run every %d minutes.",
                interval_minutes,
            )

    def trigger_now(self, job_fn: Callable[[], None]) -> None:
        """Execute the job function immediately, outside the regular schedule.

        Args:
            job_fn: The callable to execute right now.
        """
        logger.info("Manual trigger: running analysis now.")
        job_fn()

    def stop(self) -> None:
        """Gracefully shut down the scheduler if it is running."""
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)
            logger.info("Scheduler stopped.")

    @property
    def is_running(self) -> bool:
        """True if the scheduler is currently active."""
        return self._scheduler.running
