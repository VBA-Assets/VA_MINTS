"""どの子の画面も、開いた直後に Esc で閉じられる（2026-12-19。VA Document で、キーの入力先が後ろの欄に残り、Esc が効かなかったのを
班長が見つけ、同じ作りの画面を確かめた）。名前はすべて架空のもの。"""
import ast
import tkinter as tk
from pathlib import Path

import pytest

from va_mints.ui import app as ui
from va_mints.ui import platform_support

OPEN = {
    "オプション": lambda w, folder: w._open_options(),
    "完了のお知らせ": lambda w, folder: w._show_completion_dialog("架空の更新を終えました。", folder=folder),
}


@pytest.mark.parametrize("name", OPEN)
def test_escape_closes_dialog_just_opened(app, name, tmp_path, monkeypatch):
    opened = []
    monkeypatch.setattr(platform_support, "open_folder", opened.append)
    app.deiconify()
    app.update()
    app.focus_force()
    app.update()
    assert app.focus_get() is not None, "キーボードの焦点を得られなかった（ほかの画面を操作中など）"
    left = []

    def dialogs():
        return [c for c in app.winfo_children() if isinstance(c, tk.Toplevel)]

    def press():
        try:
            before = len(dialogs())
            app.focus_get().event_generate("<Escape>")
            app.update()
            left.append((before, len(dialogs())))
        finally:
            for d in dialogs():                 # 閉じられなかったときも、試験を止めない
                d.destroy()
    app.after(300, press)
    OPEN[name](app, tmp_path)
    assert left == [(1, 0)]
    assert opened == []                         # Esc では、フォルダを開かない


def test_every_dialog_is_listed():
    """画面（Toplevel）を足したら、OPEN にも足す。"""
    folder = Path(ui.__file__).parent
    found = {(path.name, node.name) for path in folder.rglob("*.py")
             for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
             if isinstance(node, ast.FunctionDef) and any(
                 isinstance(n, ast.Call) and ast.unparse(n.func) == "tk.Toplevel" for n in ast.walk(node))}
    assert found == {("app.py", "_open_options"), ("app.py", "_show_completion_dialog"),
                     ("tooltip.py", "show")}    # ツールチップは、キーを受けない
