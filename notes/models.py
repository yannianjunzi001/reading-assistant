from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class ReadingNote:
    content: str
    book_name: str = ""
    note_type: str = "摘抄"  # 摘抄 / 感悟 / 摘要
    tags: str = ""
    id: Optional[int] = None
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


@dataclass
class Summary:
    content: str
    note_ids: str = ""  # 逗号分隔的笔记 ID
    days: int = 1
    id: Optional[int] = None
    created_at: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
