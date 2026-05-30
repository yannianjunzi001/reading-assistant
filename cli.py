#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from notes.models import ReadingNote, Summary
from notes.storage import NoteStorage

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "notes.db")
storage = NoteStorage(DB_PATH)

MENU = """
📖 读书笔记助手
━━━━━━━━━━━━━━━━━━
  1. 添加笔记
  2. 查看最近笔记
  3. 按天数查看笔记
  4. 删除笔记
  5. 导出笔记（用于总结）
  6. 保存总结
  7. 查看历史总结
  0. 退出
━━━━━━━━━━━━━━━━━━"""


def add_note():
    print("\n📝 添加读书笔记")
    print("  格式：《书名》笔记内容")
    print("  输入 q 返回菜单\n")
    content = input("  > ").strip()
    if content == "q":
        return
    if not content:
        print("  ❌ 内容不能为空")
        return

    import re
    match = re.search(r"《(.+?)》", content)
    book_name = match.group(1) if match else ""

    note_type = input("  类型 (1=摘抄 2=感悟 3=摘要，默认1): ").strip()
    type_map = {"1": "摘抄", "2": "感悟", "3": "摘要"}
    note_type = type_map.get(note_type, "摘抄")

    note = ReadingNote(content=content, book_name=book_name, note_type=note_type)
    nid = storage.add_note(note)
    print(f"  ✅ 已保存笔记 #{nid}")


def list_notes(notes):
    if not notes:
        print("  📭 暂无笔记")
        return
    print(f"\n  {'ID':<5} {'日期':<12} {'类型':<6} {'书名':<12} {'内容'}")
    print("  " + "─" * 70)
    for n in notes:
        book = n.book_name[:10] if n.book_name else "-"
        preview = n.content[:40] + ("..." if len(n.content) > 40 else "")
        print(f"  {n.id:<5} {n.created_at[:10]:<12} {n.note_type:<6} {book:<12} {preview}")
    print(f"\n  共 {len(notes)} 条笔记")


def view_recent():
    limit = input("\n  显示条数 (默认20): ").strip()
    limit = int(limit) if limit.isdigit() else 20
    notes = storage.get_recent_notes(limit)
    list_notes(notes)


def view_by_days():
    days = input("\n  查看最近几天 (默认1): ").strip()
    days = int(days) if days.isdigit() else 1
    notes = storage.get_notes_by_days(days)
    list_notes(notes)


def delete_note():
    nid = input("\n  输入要删除的笔记 ID: ").strip()
    if not nid.isdigit():
        print("  ❌ 请输入数字 ID")
        return
    if storage.delete_note(int(nid)):
        print(f"  ✅ 已删除笔记 #{nid}")
    else:
        print(f"  ❌ 笔记 #{nid} 不存在")


def export_notes():
    days = input("\n  导出最近几天的笔记 (默认1): ").strip()
    days = int(days) if days.isdigit() else 1
    notes = storage.get_notes_by_days(days)
    if not notes:
        print("  📭 暂无笔记可导出")
        return

    print("\n" + "=" * 60)
    print(f"以下是我最近 {days} 天的读书笔记（共 {len(notes)} 条），请帮我总结：")
    print("=" * 60)
    for n in notes:
        book = f"《{n.book_name}》" if n.book_name else ""
        print(f"\n[{n.created_at[:10]}] {n.note_type} {book}")
        print(n.content)
    print("\n" + "=" * 60)
    print("请根据以上笔记，生成一篇读书总结，包含：")
    print("1. 标题")
    print("2. 核心收获（3-5 个要点）")
    print("3. 精彩摘录（2-3 段）")
    print("4. 感悟与行动建议")
    print("=" * 60)
    print("\n👆 复制以上内容，粘贴到你的 Claude 中即可生成总结\n")


def save_summary():
    print("\n📋 保存总结")
    print("  请粘贴你的总结内容，输入空行后按回车结束：\n")
    lines = []
    while True:
        line = input()
        if line == "":
            break
        lines.append(line)
    content = "\n".join(lines)
    if not content.strip():
        print("  ❌ 内容为空，取消保存")
        return

    days = input("  总结覆盖的天数 (默认1): ").strip()
    days = int(days) if days.isdigit() else 1

    sid = storage.add_summary(Summary(content=content, days=days))
    print(f"  ✅ 已保存总结 #{sid}")


def view_summaries():
    from notes.storage import NoteStorage
    conn = storage._get_conn()
    rows = conn.execute("SELECT * FROM summaries ORDER BY created_at DESC LIMIT 10").fetchall()
    conn.close()
    if not rows:
        print("  📭 暂无总结")
        return
    for r in rows:
        print(f"\n  ── 总结 #{r['id']} ({r['created_at']}) 覆盖{r['days']}天 ──")
        preview = r["content"][:200] + ("..." if len(r["content"]) > 200 else "")
        print(f"  {preview}")


def main():
    while True:
        print(MENU)
        choice = input("  请选择: ").strip()

        if choice == "1":
            add_note()
        elif choice == "2":
            view_recent()
        elif choice == "3":
            view_by_days()
        elif choice == "4":
            delete_note()
        elif choice == "5":
            export_notes()
        elif choice == "6":
            save_summary()
        elif choice == "7":
            view_summaries()
        elif choice == "0":
            print("  👋 再见！")
            break
        else:
            print("  ❌ 无效选项，请重新选择")


if __name__ == "__main__":
    main()
