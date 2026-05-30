import os
from flask import Flask, request, jsonify, render_template
from notes.models import ReadingNote, Summary
from notes.storage import NoteStorage
from config import Config

app = Flask(__name__, template_folder="templates/web")

db_path = Config.DATABASE_PATH
storage = NoteStorage(db_path)


def _note_to_dict(note: ReadingNote) -> dict:
    return {
        "id": note.id,
        "content": note.content,
        "book_name": note.book_name,
        "note_type": note.note_type,
        "tags": note.tags,
        "created_at": note.created_at,
    }


def _summary_to_dict(summary: Summary) -> dict:
    return {
        "id": summary.id,
        "content": summary.content,
        "note_ids": summary.note_ids,
        "days": summary.days,
        "created_at": summary.created_at,
    }


@app.route("/")
def index():
    return render_template("index.html")


# ---- Notes API ----


@app.route("/api/notes", methods=["GET"])
def get_notes():
    days = request.args.get("days", type=int)
    if days:
        notes = storage.get_notes_by_days(days)
    else:
        notes = storage.get_recent_notes()
    return jsonify([_note_to_dict(n) for n in notes])


@app.route("/api/notes/count", methods=["GET"])
def get_note_count():
    count = storage.get_note_count()
    return jsonify({"count": count})


@app.route("/api/notes", methods=["POST"])
def create_note():
    data = request.get_json(silent=True) or {}
    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "content is required"}), 400

    import re
    match = re.search(r"《(.+?)》", content)
    auto_book = match.group(1) if match else ""
    book_name = data.get("book_name", "").strip() or auto_book

    note = ReadingNote(
        content=content,
        book_name=book_name,
        note_type=data.get("note_type", "摘抄"),
        tags=data.get("tags", ""),
    )
    note_id = storage.add_note(note)
    return jsonify({"id": note_id, "message": "笔记已保存"}), 201


@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    deleted = storage.delete_note(note_id)
    if deleted:
        return jsonify({"message": "笔记已删除"})
    return jsonify({"error": "笔记不存在"}), 404


@app.route("/api/notes/export", methods=["POST"])
def export_notes():
    data = request.get_json(silent=True) or {}
    days = data.get("days", 1)
    notes = storage.get_notes_by_days(days)
    if not notes:
        return jsonify({"error": "暂无笔记可导出"}), 404

    lines = []
    lines.append(f"以下是我最近 {days} 天的读书笔记（共 {len(notes)} 条），请帮我总结：\n")
    lines.append("=" * 50)
    for n in notes:
        book_part = f"《{n.book_name}》" if n.book_name else ""
        lines.append(f"\n[{n.created_at[:10]}] {n.note_type} {book_part}")
        lines.append(n.content)
    lines.append("\n" + "=" * 50)
    lines.append("\n请根据以上笔记，生成一篇读书总结，包含：")
    lines.append("1. 标题")
    lines.append("2. 核心收获（3-5 个要点）")
    lines.append("3. 精彩摘录（2-3 段）")
    lines.append("4. 感悟与行动建议")

    return jsonify({"text": "\n".join(lines), "count": len(notes)})


# ---- Summaries API ----


@app.route("/api/summaries", methods=["POST"])
def create_summary():
    data = request.get_json(silent=True) or {}
    content = data.get("content", "").strip()
    if not content:
        return jsonify({"error": "content is required"}), 400

    summary = Summary(
        content=content,
        days=data.get("days", 1),
        note_ids=data.get("note_ids", ""),
    )
    summary_id = storage.add_summary(summary)
    return jsonify({"id": summary_id, "message": "总结已保存"}), 201


@app.route("/api/summaries/latest", methods=["GET"])
def get_latest_summary():
    summary = storage.get_latest_summary()
    if summary:
        return jsonify(_summary_to_dict(summary))
    return jsonify({"error": "暂无总结"}), 404


if __name__ == "__main__":
    port = Config.FLASK_PORT
    debug = Config.FLASK_DEBUG
    app.run(host="0.0.0.0", port=port, debug=debug)
