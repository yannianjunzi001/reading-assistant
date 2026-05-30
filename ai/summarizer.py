from anthropic import Anthropic
from notes.models import ReadingNote
from config import Config


SYSTEM_PROMPT = """你是一位善于总结读书笔记的助手。用户会给你一批读书笔记（摘抄和感悟），请你生成一篇高质量的读书总结。

总结要求：
1. 标题简洁有力，体现这段时间的阅读主题
2. 提炼核心收获（3-5 个要点）
3. 精选精彩摘录（2-3 段最值得回味的文字）
4. 写一段个人感悟或行动建议
5. 语言风格：温暖、有深度、能引发思考
6. 适合在微信公众号发布，排版清晰美观

输出格式（纯文本，用空行分隔段落）：
标题
---
核心收获
---
精彩摘录
---
感悟与行动"""


class Summarizer:
    def __init__(self):
        if not Config.CLAUDE_API_KEY:
            raise ValueError("CLAUDE_API_KEY 未配置，请在 .env 文件中设置")
        self.client = Anthropic(api_key=Config.CLAUDE_API_KEY)

    def summarize(self, notes: list[ReadingNote], days: int) -> str:
        notes_text = []
        for note in notes:
            book = f"《{note.book_name}》" if note.book_name else ""
            notes_text.append(f"[{note.created_at[:10]}] {book} {note.content}")

        user_message = f"以下是最近 {days} 天的读书笔记（共 {len(notes)} 条）：\n\n" + "\n\n".join(notes_text)

        response = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            timeout=30,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text

    def format_for_publish(self, summary_text: str) -> dict:
        sections = summary_text.split("---")
        title = sections[0].strip() if len(sections) > 0 else "读书总结"
        core = sections[1].strip() if len(sections) > 1 else ""
        quotes = sections[2].strip() if len(sections) > 2 else ""
        reflection = sections[3].strip() if len(sections) > 3 else ""

        return {
            "title": title,
            "core": core,
            "quotes": quotes,
            "reflection": reflection,
        }
