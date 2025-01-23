import logging
from flask import Flask, jsonify, request
from src.services.speech_analysis import SpeechAnalysisService

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

logging.info("Setting up services.")
speech_analysis_service = SpeechAnalysisService(csv_path="src/assets/inputs.csv")
logging.info("Services set up.")


@app.before_request
def log_request_info():
    logger.info(
        f"Endpoint: {request.endpoint}, Method: {request.method}, URL: {request.url}"
    )


@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"


@app.route("/general_stats/<member_name>")
def general_stats(member_name):
    stats = speech_analysis_service.get_general_stats(member_name)
    return jsonify(stats)


@app.route("/emotion_stats/<member_name>")
def emotion_stats(member_name):
    stats = speech_analysis_service.get_emotion_stats(member_name)
    return jsonify(stats)


if __name__ == "__main__":
    app.run(debug=True)
