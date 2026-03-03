from src.presentation.app import create_app
from src.presentation.config import Config

app = create_app()

if __name__ == "__main__":
    # use_reloader=False: prevents APScheduler from spawning duplicate threads
    # when Flask's development reloader restarts the process.
    # threaded=False: curl_cffi's libcurl session is not thread-safe across
    # Werkzeug worker threads — single-threaded mode keeps all requests on
    # the same thread where the session was created.
    app.run(
        debug=Config.FLASK_DEBUG,
        use_reloader=False,
        threaded=False,
        host="127.0.0.1",
        port=5000,
    )
