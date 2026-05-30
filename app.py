from flask import Flask, request, make_response
from config import Config
from notes.storage import NoteStorage
from ai.summarizer import Summarizer
from wechat.verify import verify_signature
from wechat.handler import handle_message

app = Flask(__name__)
storage = NoteStorage(Config.DATABASE_PATH)
summarizer = Summarizer()


@app.route("/wechat", methods=["GET", "POST"])
def wechat():
    if request.method == "GET":
        signature = request.args.get("signature", "")
        timestamp = request.args.get("timestamp", "")
        nonce = request.args.get("nonce", "")
        echostr = request.args.get("echostr", "")
        if verify_signature(signature, timestamp, nonce):
            return echostr
        return "verification failed", 403

    try:
        xml_data = request.data.decode("utf-8")
        if not xml_data.strip():
            return ""
        reply = handle_message(xml_data, storage, summarizer)
        resp = make_response(reply)
        resp.content_type = "application/xml"
        return resp
    except UnicodeDecodeError:
        return ""
    except Exception:
        return ""


@app.route("/")
def index():
    return "📖 读书笔记助手运行中"


@app.route("/health")
def health():
    return {"status": "ok", "notes_count": storage.get_note_count()}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.FLASK_PORT, debug=Config.FLASK_DEBUG)
