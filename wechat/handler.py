import re
import xml.etree.ElementTree as ET
from datetime import datetime

from notes.models import ReadingNote
from notes.storage import NoteStorage
from ai.summarizer import Summarizer


HELP_TEXT = """📖 读书笔记助手 使用说明：

📝 发送读书笔记：
直接发送文字内容，自动收录为读书摘抄。
格式建议：《书名》内容...

📊 生成总结：
发送「总结」+ 天数，如：
• 总结 3天
• 总结 7天
默认总结最近 1 天的笔记。

📋 查看笔记：
发送「笔记」查看最近的笔记列表。

❓ 帮助：
发送「帮助」显示本说明。"""


def parse_xml(xml_str: str) -> dict:
    root = ET.fromstring(xml_str)
    msg = {}
    for child in root:
        msg[child.tag] = child.text or ""
    return msg


def escape_cdata(text: str) -> str:
    return text.replace("]]>", "]]]]><![CDATA[>")


def build_reply(to_user: str, from_user: str, content: str) -> str:
    to_user = escape_cdata(to_user)
    from_user = escape_cdata(from_user)
    content = escape_cdata(content)
    return f"""<xml>
<ToUserName><![CDATA[{to_user}]]></ToUserName>
<FromUserName><![CDATA[{from_user}]]></FromUserName>
<CreateTime>{int(datetime.now().timestamp())}</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content}]]></Content>
</xml>"""


def extract_book_name(content: str) -> str:
    match = re.search(r"《(.+?)》", content)
    return match.group(1) if match else ""


def handle_message(xml_str: str, storage: NoteStorage, summarizer: Summarizer) -> str:
    try:
        msg = parse_xml(xml_str)
    except ET.ParseError:
        return ""

    msg_type = msg.get("MsgType", "")
    from_user = msg.get("FromUserName", "")
    to_user = msg.get("ToUserName", "")

    if msg_type != "text":
        return build_reply(from_user, to_user, "目前仅支持文本消息哦～")

    content = msg.get("Content", "").strip()
    if not content:
        return build_reply(from_user, to_user, "消息内容为空哦～")

    # 帮助
    if content in ("帮助", "help", "?", "？"):
        return build_reply(from_user, to_user, HELP_TEXT)

    # 查看笔记
    if content in ("笔记", "列表", "list"):
        notes = storage.get_recent_notes(10)
        if not notes:
            return build_reply(from_user, to_user, "📭 还没有读书笔记，快发送一条吧！")
        lines = ["📋 最近的读书笔记：\n"]
        for i, note in enumerate(notes, 1):
            book = f"《{note.book_name}》" if note.book_name else ""
            preview = note.content[:50] + ("..." if len(note.content) > 50 else "")
            lines.append(f"{i}. [{note.created_at[:10]}] {book}{preview}")
        lines.append(f"\n共 {storage.get_note_count()} 条笔记")
        return build_reply(from_user, to_user, "\n".join(lines))

    # 总结
    if content.startswith("总结"):
        days_match = re.search(r"(\d+)", content)
        days = int(days_match.group(1)) if days_match else 1
        notes = storage.get_notes_by_days(days)
        if not notes:
            return build_reply(from_user, to_user, f"📭 最近 {days} 天没有读书笔记，无法生成总结。")
        try:
            summary_text = summarizer.summarize(notes, days)
            from notes.models import Summary
            note_ids = ",".join(str(n.id) for n in notes)
            storage.add_summary(Summary(content=summary_text, note_ids=note_ids, days=days))
            return build_reply(from_user, to_user, summary_text)
        except Exception as e:
            return build_reply(from_user, to_user, f"❌ 生成总结失败：{str(e)}")

    # 默认：存为读书笔记
    book_name = extract_book_name(content)
    note = ReadingNote(content=content, book_name=book_name, note_type="摘抄")
    note_id = storage.add_note(note)
    book_info = f"《{book_name}》" if book_name else ""
    return build_reply(from_user, to_user, f"✅ 已收录读书笔记 #{note_id} {book_info}\n\n发送「总结 3天」可生成最近 3 天的读书总结")
