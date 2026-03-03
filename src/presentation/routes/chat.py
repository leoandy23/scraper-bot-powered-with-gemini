from flask import Blueprint, current_app, jsonify, request

from src.application.use_cases.chat_with_analysis import ChatWithAnalysisUseCase

bp = Blueprint("chat", __name__, url_prefix="/chat")


@bp.route("/message", methods=["POST"])
def message():
    """Process a chat message and return the assistant's reply as JSON.

    Expected request body: ``{"message": "..."}``

    Returns:
        200: ``{"reply": "..."}``
        400: ``{"error": "..."}`` for missing/empty message or uninitialized chat.
        500: ``{"error": "..."}`` for unexpected failures.
    """
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    chat_uc: ChatWithAnalysisUseCase = current_app.extensions["chat_uc"]

    if not chat_uc.is_ready:
        return jsonify(
            {"error": "No analysis loaded yet. Click 'Analyze Now' first."}
        ), 400

    try:
        reply = chat_uc.execute(user_message)
        return jsonify({"reply": reply})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500
