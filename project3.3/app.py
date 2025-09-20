from flask import Flask, request, jsonify ,send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import requests
from models import FAQQuestion
from extensions import db        


app = Flask(__name__)
CORS(app)

app.config.from_object("config")

db.init_app(app)


@app.route('/')
def home():
    return jsonify({'status': 'online'})

@app.route('/get_faq')
def get_faq():
    faqs = FAQQuestion.query.all()
    result = [{'question': faq.question, 'description': faq.description} for faq in faqs]
    return jsonify(result)


@app.route('/send_message', methods=['POST'])
def send_message():
    data = request.get_json(silent=True) or {}
    user_message = data.get('message', '').strip()

    try:
        rasa_response = requests.post(
            "http://localhost:5005/webhooks/rest/webhook",
            json={"sender": "user", "message": user_message},
            timeout=10
        )
        rasa_response.raise_for_status()
    except requests.RequestException as e:
        return jsonify({"response": "Erreur : impossible de contacter Rasa.", "format": "text"}), 502

    try:
        responses = rasa_response.json()
    except ValueError:
        return jsonify({"response": "Erreur : réponse Rasa non valide.", "format": "text"}), 502

    # collect text responses (preserve newlines)
    texts = [r.get("text") for r in responses if "text" in r]
    bot_reply = "\n\n".join(texts) if texts else "Désolé, pas de réponse."

    # If the reply contains markdown-like markers, tell front-end to render as markdown
    format_hint = "markdown" if ("**" in bot_reply or "-" in bot_reply or "`" in bot_reply or "\n" in bot_reply) else "text"

    return jsonify({"response": bot_reply, "format": format_hint}), 200


@app.route('/pdf77')
def get_pdf():
    return send_file("static/77.pdf", mimetype='application/pdf')
