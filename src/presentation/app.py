import atexit

from flask import Flask

from src.application.services.analysis_service import AnalysisService
from src.application.services.chat_service import ChatService
from src.application.services.scheduler_service import SchedulerService
from src.application.use_cases.analyze_latest_post import AnalyzeLatestPostUseCase
from src.application.use_cases.chat_with_analysis import ChatWithAnalysisUseCase
from src.infrastructure.ai.gemini_analyzer import GeminiAnalyzer
from src.infrastructure.ai.gemini_client_factory import GeminiClientFactory
from src.infrastructure.repositories.sp500_repository import SP500Repository
from src.infrastructure.scrapers.truth_social_scraper import TruthSocialScraper
from src.presentation.config import Config
from src.presentation.routes.analysis import bp as analysis_bp
from src.presentation.routes.chat import bp as chat_bp
from src.presentation.routes.dashboard import bp as dashboard_bp


def create_app() -> Flask:
    """Flask application factory.

    Builds the full dependency graph, wires all components together,
    registers blueprints, starts the background scheduler, and returns
    the configured Flask application.
    """
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config["SECRET_KEY"] = Config.SECRET_KEY

    # ------------------------------------------------------------------ #
    # Dependency graph (composition root)                                  #
    # ------------------------------------------------------------------ #
    scraper = TruthSocialScraper()
    company_repo = SP500Repository()
    gemini_factory = GeminiClientFactory(
        api_key=Config.GEMINI_API_KEY,
        model_name=Config.GEMINI_MODEL,
    )
    analyzer = GeminiAnalyzer(factory=gemini_factory)

    analysis_svc = AnalysisService(
        scraper=scraper,
        company_repo=company_repo,
        analyzer=analyzer,
    )
    chat_svc = ChatService(
        api_key=Config.GEMINI_API_KEY,
        model_name=Config.GEMINI_MODEL,
    )

    analyze_uc = AnalyzeLatestPostUseCase(analysis_service=analysis_svc)
    chat_uc = ChatWithAnalysisUseCase(chat_service=chat_svc)

    # Store use cases for route access via current_app.extensions
    app.extensions["analyze_uc"] = analyze_uc
    app.extensions["chat_uc"] = chat_uc

    # ------------------------------------------------------------------ #
    # Custom Jinja2 filters                                                #
    # ------------------------------------------------------------------ #
    @app.template_filter("market_cap")
    def format_market_cap(value: float | None) -> str:
        if value is None:
            return "N/A"
        if value >= 1e12:
            return f"${value / 1e12:.2f}T"
        if value >= 1e9:
            return f"${value / 1e9:.1f}B"
        return f"${value / 1e6:.0f}M"

    # ------------------------------------------------------------------ #
    # Blueprints                                                           #
    # ------------------------------------------------------------------ #
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(chat_bp)

    # ------------------------------------------------------------------ #
    # Background scheduler                                                 #
    # ------------------------------------------------------------------ #
    scheduler = SchedulerService()
    scheduler.start(
        job_fn=analyze_uc.execute,
        interval_minutes=Config.SCHEDULER_INTERVAL_MINUTES,
    )
    atexit.register(scheduler.stop)

    return app
