"""Entry point for running the EduNexa EMS Flask server."""

from app import create_app
from app.core.config import Config

app = create_app()

if __name__ == "__main__":
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG)
