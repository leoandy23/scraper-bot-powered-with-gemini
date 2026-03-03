from flask import Blueprint, current_app, flash, redirect, url_for

from src.application.use_cases.analyze_latest_post import AnalyzeLatestPostUseCase
from src.application.use_cases.chat_with_analysis import ChatWithAnalysisUseCase

bp = Blueprint("analysis", __name__)


@bp.route("/analyze", methods=["POST"])
def trigger():
    """Run the full analysis pipeline manually and refresh the dashboard.

    On success: updates the chat context with the new result and redirects to
    the dashboard. On failure: flashes an error message and redirects.
    """
    analyze_uc: AnalyzeLatestPostUseCase = current_app.extensions["analyze_uc"]
    chat_uc: ChatWithAnalysisUseCase = current_app.extensions["chat_uc"]

    try:
        result = analyze_uc.execute()
        chat_uc.set_context(result)
        flash("Analysis completed successfully.", "success")
    except Exception as exc:
        flash(f"Analysis failed: {exc}", "danger")

    return redirect(url_for("dashboard.index"))
