from flask import Blueprint, current_app, render_template

from src.application.use_cases.analyze_latest_post import AnalyzeLatestPostUseCase

bp = Blueprint("dashboard", __name__)


@bp.route("/")
def index():
    """Render the main dashboard with the latest analysis result."""
    analyze_uc: AnalyzeLatestPostUseCase = current_app.extensions["analyze_uc"]
    return render_template("index.html", result=analyze_uc.latest_result)
