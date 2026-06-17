#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wizard UI components for Excel Splitter.
"""

import os
import tkinter as tk
from tkinter import StringVar, filedialog
from typing import Callable, Dict, List, Optional

import ttkbootstrap as ttk
from ttkbootstrap.constants import *

APP_BG = "#F4F7FB"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#D7E3F8"
PRIMARY = "#3E67FA"
PRIMARY_SOFT = "#EAF0FF"
TEXT = "#0F172A"
TEXT_MUTED = "#64748B"
SUCCESS = "#12B76A"
SUCCESS_SOFT = "#ECFDF3"
WARNING = "#F79009"
WARNING_SOFT = "#FFF7ED"
ERROR = "#F04438"
ERROR_SOFT = "#FEF3F2"
NAV_BG = "#132543"
NAV_ITEM_BG = "#1E3A66"
NAV_ITEM_ACTIVE = "#2E5BC4"
NAV_TEXT = "#D8E5FF"
NAV_TEXT_ACTIVE = "#FFFFFF"
PANEL_BG = "#F8FBFF"
FONT_FAMILY = "Noto Sans CJK SC"
SURFACE_BG = "#FFFFFF"


class SideNav(tk.Frame):
    """Left-side wizard navigation."""

    def __init__(self, parent, steps: List[str], on_step_click: Callable[[int], None]):
        super().__init__(parent, bg=NAV_BG, width=180)
        self.pack_propagate(False)
        self.steps = steps
        self.on_step_click = on_step_click
        self.max_unlocked = 0
        self.current_step = 0
        self.completed: set[int] = set()
        self.item_frames: List[tk.Frame] = []
        self._build()

    def _build(self):
        title = tk.Label(
            self,
            text="处理步骤",
            bg=NAV_BG,
            fg="#AFC4F8",
            font=(FONT_FAMILY, 11, "bold"),
            anchor="w",
        )
        title.pack(fill=X, padx=16, pady=(14, 4))
        subtitle = tk.Label(
            self,
            text="Wizard",
            bg=NAV_BG,
            fg="#7FA2E8",
            font=(FONT_FAMILY, 8),
            anchor="w",
        )
        subtitle.pack(fill=X, padx=16, pady=(0, 8))

        for idx, name in enumerate(self.steps):
            row = tk.Frame(self, bg=NAV_ITEM_BG, cursor="hand2", height=62)
            row.pack(fill=X, padx=10, pady=4)
            row.pack_propagate(False)
            row.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            indicator = tk.Frame(row, width=3, bg=NAV_ITEM_BG)
            indicator.pack(side=LEFT, fill=Y)
            indicator.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            num = tk.Label(
                row,
                text=f"{idx + 1}",
                width=2,
                bg="#3D5FA8",
                fg="#FFFFFF",
                font=(FONT_FAMILY, 10, "bold"),
                padx=8,
                pady=6,
            )
            num.pack(side=LEFT, padx=(8, 8), pady=8)
            num.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            text_block = tk.Frame(row, bg=row.cget("bg"))
            text_block.pack(side=LEFT, fill=X, expand=YES, pady=8)
            text_block.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            title_lbl = tk.Label(
                text_block,
                text=name,
                bg=row.cget("bg"),
                fg=NAV_TEXT,
                font=(FONT_FAMILY, 10, "bold"),
                anchor="w",
            )
            title_lbl.pack(fill=X)
            title_lbl.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            state_lbl = tk.Label(
                text_block,
                text="未开始",
                bg=row.cget("bg"),
                fg="#9FB3E8",
                font=(FONT_FAMILY, 8),
                anchor="w",
            )
            state_lbl.pack(fill=X, pady=(2, 0))
            state_lbl.bind("<Button-1>", lambda e, i=idx: self._handle_click(i))

            row._title_lbl = title_lbl
            row._state_lbl = state_lbl
            row._num_lbl = num
            row._indicator = indicator
            self.item_frames.append(row)

        self.update_state(current_step=0, max_unlocked=0, completed=set())

    def _handle_click(self, idx: int):
        if idx <= self.max_unlocked:
            self.on_step_click(idx)

    def update_state(self, current_step: int, max_unlocked: int, completed: set[int]):
        self.current_step = current_step
        self.max_unlocked = max_unlocked
        self.completed = completed
        for idx, row in enumerate(self.item_frames):
            if idx == current_step:
                bg = NAV_ITEM_ACTIVE
                fg = NAV_TEXT_ACTIVE
                state_text = "当前步骤"
                state_fg = "#D7E2FF"
                indicator_bg = "#FFFFFF"
            elif idx in completed:
                bg = NAV_ITEM_BG
                fg = NAV_TEXT
                state_text = "已完成"
                state_fg = "#7FE6B2"
                indicator_bg = "#6BE5A9"
            elif idx <= max_unlocked:
                bg = NAV_ITEM_BG
                fg = NAV_TEXT
                state_text = "可进入"
                state_fg = "#B4C6EE"
                indicator_bg = NAV_ITEM_BG
            else:
                bg = "#1F3158"
                fg = "#8EA3D8"
                state_text = "未解锁"
                state_fg = "#7F92BE"
                indicator_bg = "#1F3158"

            row.configure(bg=bg)
            row._indicator.configure(bg=indicator_bg)
            row._title_lbl.configure(bg=bg, fg=fg)
            row._state_lbl.configure(bg=bg, fg=state_fg, text=state_text)
            row._num_lbl.configure(bg="#3D5FA8" if idx <= max_unlocked else "#2B3C67")


class WizardPage(tk.Frame):
    """Base wizard page with common content and nav region."""

    def __init__(self, parent, title: str, subtitle: str):
        super().__init__(parent, bg=CARD_BG)
        self.prev_handler: Optional[Callable[[], None]] = None
        self.next_handler: Optional[Callable[[], None]] = None

        self.panel = tk.Frame(
            self,
            bg=PANEL_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        self.panel.pack(fill=BOTH, expand=YES, padx=14, pady=14)

        header = tk.Frame(self.panel, bg=PANEL_BG)
        header.pack(fill=X, padx=22, pady=(16, 8))

        self.title_lbl = tk.Label(
            header,
            text=title,
            bg=PANEL_BG,
            fg=TEXT,
            font=(FONT_FAMILY, 18, "bold"),
            anchor="w",
        )
        self.title_lbl.pack(fill=X)
        self.subtitle_lbl = tk.Label(
            header,
            text=subtitle,
            bg=PANEL_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 10),
            anchor="w",
        )
        self.subtitle_lbl.pack(fill=X, pady=(4, 0))

        divider = tk.Frame(self.panel, bg=CARD_BORDER, height=1)
        divider.pack(fill=X, padx=22, pady=(0, 6))

        self.content = tk.Frame(self.panel, bg=PANEL_BG)
        self.content.pack(fill=BOTH, expand=YES, padx=22, pady=(8, 10))

        nav_row = tk.Frame(self.panel, bg=PANEL_BG)
        nav_row.pack(fill=X, padx=22, pady=(2, 16))
        self.prev_btn = ttk.Button(
            nav_row, text="上一步", bootstyle="outline-secondary", width=12, command=self._on_prev
        )
        self.prev_btn.pack(side=LEFT)
        self.next_btn = ttk.Button(
            nav_row, text="下一步", bootstyle="primary", width=14, command=self._on_next
        )
        self.next_btn.pack(side=RIGHT)

    def set_nav_handlers(self, prev_handler: Callable[[], None], next_handler: Callable[[], None]):
        self.prev_handler = prev_handler
        self.next_handler = next_handler

    def set_nav_state(
        self,
        prev_enabled: bool,
        next_enabled: bool,
        next_text: str = "下一步",
        next_style: str = "primary",
    ):
        self.prev_btn.configure(state=NORMAL if prev_enabled else DISABLED)
        self.next_btn.configure(state=NORMAL if next_enabled else DISABLED, text=next_text, bootstyle=next_style)

    def _on_prev(self):
        if self.prev_handler:
            self.prev_handler()

    def _on_next(self):
        if self.next_handler:
            self.next_handler()


class StepFilePage(WizardPage):
    """Step 1: Select file."""

    def __init__(self, parent, on_file_browse: Callable[[str], None]):
        super().__init__(parent, "Step 1 / 选择文件", "选择待处理的 Excel 文件（.xlsx / .xls）")
        self.on_file_browse = on_file_browse
        self.file_path = StringVar()
        self.file_name = StringVar(value="尚未选择文件")
        self.meta_text = StringVar(value="请选择一个文件后继续。")

        self._build_content()

    def _build_content(self):
        name_lbl = tk.Label(
            self.content, textvariable=self.file_name, bg=PANEL_BG, fg=TEXT, font=(FONT_FAMILY, 15, "bold"), anchor="w"
        )
        name_lbl.pack(fill=X)

        meta_lbl = tk.Label(
            self.content, textvariable=self.meta_text, bg=PANEL_BG, fg=TEXT_MUTED, font=(FONT_FAMILY, 10), anchor="w"
        )
        meta_lbl.pack(fill=X, pady=(4, 12))

        form_card = tk.Frame(
            self.content,
            bg=SURFACE_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        form_card.pack(fill=X, pady=(0, 2))
        row = tk.Frame(form_card, bg=SURFACE_BG)
        row.pack(fill=X, padx=12, pady=12)
        self.path_entry = ttk.Entry(row, textvariable=self.file_path, state="readonly", font=(FONT_FAMILY, 11))
        self.path_entry.pack(side=LEFT, fill=X, expand=YES, padx=(0, 10))
        self.browse_btn = ttk.Button(row, text="浏览文件", bootstyle="primary", width=12, command=self._browse)
        self.browse_btn.pack(side=RIGHT)

        tips = tk.Label(
            self.content,
            text="提示：建议优先使用 testdata 目录中的示例文件，便于快速验证完整流程。",
            bg=PANEL_BG,
            fg="#5B6B84",
            font=(FONT_FAMILY, 9),
            anchor="w",
        )
        tips.pack(fill=X, pady=(10, 0))

    def _browse(self):
        path = filedialog.askopenfilename(
            title="选择 Excel 文件",
            filetypes=[
                ("Excel 文件", "*.xlsx *.xls"),
                ("Excel 2007+", "*.xlsx"),
                ("Excel 97-2003", "*.xls"),
                ("所有文件", "*.*"),
            ],
        )
        if path:
            self.set_file(path)
            self.on_file_browse(path)

    def set_file(self, file_path: str):
        self.file_path.set(file_path)
        self.file_name.set(os.path.basename(file_path))
        self.meta_text.set("文件已载入，点击“下一步”或等待自动推进。")

    def clear_file(self):
        self.file_path.set("")
        self.file_name.set("尚未选择文件")
        self.meta_text.set("请选择一个文件后继续。")

    def set_interactive(self, enabled: bool):
        self.browse_btn.configure(state=NORMAL if enabled else DISABLED)


class StepSheetPage(WizardPage):
    """Step 2: Select sheet."""

    def __init__(self, parent, on_sheet_selected: Callable[[str], None]):
        super().__init__(parent, "Step 2 / 确认工作表", "选择需要处理的工作表（Sheet）")
        self.on_sheet_selected = on_sheet_selected
        self.selected_sheet = StringVar()
        self.info_text = StringVar(value="请先完成 Step 1。")
        self.sheets: List[str] = []
        self._build_content()

    def _build_content(self):
        info_lbl = tk.Label(
            self.content, textvariable=self.info_text, bg=PANEL_BG, fg=TEXT_MUTED, font=(FONT_FAMILY, 10), anchor="w"
        )
        info_lbl.pack(fill=X, pady=(0, 8))
        form_card = tk.Frame(
            self.content,
            bg=SURFACE_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        form_card.pack(fill=X)
        self.combo = ttk.Combobox(
            form_card, textvariable=self.selected_sheet, state=DISABLED, font=(FONT_FAMILY, 11)
        )
        self.combo.pack(fill=X, padx=12, pady=12)
        self.combo.bind("<<ComboboxSelected>>", self._sheet_changed)

    def _sheet_changed(self, event=None):
        value = self.selected_sheet.get()
        if value:
            self.info_text.set(f"当前已选择：{value}")
            self.on_sheet_selected(value)

    def set_sheets(self, sheets: List[str]):
        self.sheets = sheets
        self.combo["values"] = sheets
        if not sheets:
            self.selected_sheet.set("")
            self.combo.configure(state=DISABLED)
            self.info_text.set("未读取到可用工作表。")
            return

        self.selected_sheet.set(sheets[0])
        self.combo.configure(state="readonly")
        if len(sheets) == 1:
            self.info_text.set("仅检测到 1 个工作表，已自动选中。")
        else:
            self.info_text.set(f"共读取 {len(sheets)} 个工作表，请确认目标。")

    def get_selected(self) -> Optional[str]:
        value = self.selected_sheet.get()
        return value if value else None

    def clear(self):
        self.sheets = []
        self.selected_sheet.set("")
        self.combo["values"] = []
        self.combo.configure(state=DISABLED)
        self.info_text.set("请先完成 Step 1。")


class StepColumnPage(WizardPage):
    """Step 3: Select split column."""

    def __init__(self, parent, on_column_selected: Callable[[str], None]):
        super().__init__(parent, "Step 3 / 选择拆分列", "按该列的值拆分并生成多个 Excel 文件")
        self.on_column_selected = on_column_selected
        self.selected_col = StringVar()
        self.info_text = StringVar(value="请先完成 Step 2。")
        self.columns: List[str] = []
        self._build_content()

    def _build_content(self):
        info_lbl = tk.Label(
            self.content, textvariable=self.info_text, bg=PANEL_BG, fg=TEXT_MUTED, font=(FONT_FAMILY, 10), anchor="w"
        )
        info_lbl.pack(fill=X, pady=(0, 8))
        form_card = tk.Frame(
            self.content,
            bg=SURFACE_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        form_card.pack(fill=X)
        self.combo = ttk.Combobox(
            form_card, textvariable=self.selected_col, state=DISABLED, font=(FONT_FAMILY, 11)
        )
        self.combo.pack(fill=X, padx=12, pady=12)
        self.combo.bind("<<ComboboxSelected>>", self._column_changed)

    def _column_changed(self, event=None):
        value = self.selected_col.get()
        if value:
            self.info_text.set(f"当前拆分列：{value}")
            self.on_column_selected(value)

    def set_columns(self, columns: List[str]):
        self.columns = columns
        self.combo["values"] = columns
        self.selected_col.set("")
        if columns:
            self.combo.configure(state="readonly")
            self.info_text.set(f"已读取 {len(columns)} 个列标题，请选择拆分依据。")
        else:
            self.combo.configure(state=DISABLED)
            self.info_text.set("当前工作表无可用列。")

    def get_selected(self) -> Optional[str]:
        value = self.selected_col.get()
        return value if value else None

    def clear(self):
        self.columns = []
        self.selected_col.set("")
        self.combo["values"] = []
        self.combo.configure(state=DISABLED)
        self.info_text.set("请先完成 Step 2。")


class StepSplitPage(WizardPage):
    """Step 4: Execute split and show progress."""

    def __init__(self, parent):
        super().__init__(parent, "Step 4 / 执行拆分", "确认参数后开始拆分，并查看结果")
        self.summary_text = StringVar(value="等待上一步完成。")
        self.output_dir = StringVar(value="")
        self.status_title = StringVar(value="等待开始")
        self.status_detail = StringVar(value="完成前三步后即可执行拆分。")
        self._build_content()
        self.set_status("等待开始", "完成前三步后即可执行拆分。", tone="info")

    def _build_content(self):
        summary_card = tk.Frame(
            self.content,
            bg=SURFACE_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        summary_card.pack(fill=X, pady=(0, 10))
        summary_lbl = tk.Label(
            summary_card,
            textvariable=self.summary_text,
            bg=SURFACE_BG,
            fg=TEXT,
            font=(FONT_FAMILY, 10, "bold"),
            anchor="w",
            justify="left",
        )
        summary_lbl.pack(fill=X, padx=12, pady=10)

        output_card = tk.Frame(
            self.content,
            bg=SURFACE_BG,
            highlightthickness=1,
            highlightbackground=CARD_BORDER,
            bd=0,
        )
        output_card.pack(fill=X, pady=(0, 10))

        output_header = tk.Frame(output_card, bg=SURFACE_BG)
        output_header.pack(fill=X, padx=12, pady=(10, 4))
        output_title = tk.Label(
            output_header,
            text="输出目录",
            bg=SURFACE_BG,
            fg=TEXT,
            font=(FONT_FAMILY, 10, "bold"),
            anchor="w",
        )
        output_title.pack(side=LEFT)
        output_hint = tk.Label(
            output_header,
            text="不选则默认为原文件同目录",
            bg=SURFACE_BG,
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 9),
            anchor="e",
        )
        output_hint.pack(side=RIGHT)

        output_row = tk.Frame(output_card, bg=SURFACE_BG)
        output_row.pack(fill=X, padx=12, pady=(0, 10))
        self.output_entry = ttk.Entry(output_row, textvariable=self.output_dir, state="readonly", font=(FONT_FAMILY, 11))
        self.output_entry.pack(side=LEFT, fill=X, expand=YES, padx=(0, 10))
        self.output_browse_btn = ttk.Button(output_row, text="浏览目录", bootstyle="outline-primary", width=12, command=self._browse_output_dir)
        self.output_browse_btn.pack(side=RIGHT)

        status_card = tk.Frame(self.content, bg="#F8FAFF", highlightthickness=1, highlightbackground=CARD_BORDER)
        status_card.pack(fill=X)

        self.badge = tk.Label(
            status_card,
            text="准备就绪",
            bg=PRIMARY_SOFT,
            fg=PRIMARY,
            font=(FONT_FAMILY, 9, "bold"),
            padx=10,
            pady=4,
        )
        self.badge.pack(anchor="e", padx=12, pady=(12, 4))

        title_lbl = tk.Label(
            status_card, textvariable=self.status_title, bg="#F8FAFF", fg=TEXT, font=(FONT_FAMILY, 12, "bold"), anchor="w"
        )
        title_lbl.pack(fill=X, padx=12)

        detail_lbl = tk.Label(
            status_card,
            textvariable=self.status_detail,
            bg="#F8FAFF",
            fg=TEXT_MUTED,
            font=(FONT_FAMILY, 10),
            anchor="w",
            justify="left",
        )
        detail_lbl.pack(fill=X, padx=12, pady=(4, 10))

        self.progress = ttk.Progressbar(status_card, mode="determinate", bootstyle="primary-striped")
        self.progress.pack(fill=X, padx=12, pady=(0, 12))

    def set_summary(self, file_path: str, sheet_name: str, column_name: str):
        self.summary_text.set(
            f"文件：{os.path.basename(file_path)}\n工作表：{sheet_name}\n拆分列：{column_name}"
        )

    def set_status(self, title: str, detail: str, tone: str = "info"):
        tone_map: Dict[str, tuple[str, str, str]] = {
            "info": ("准备就绪", PRIMARY_SOFT, PRIMARY),
            "success": ("已完成", SUCCESS_SOFT, SUCCESS),
            "warning": ("部分完成", WARNING_SOFT, WARNING),
            "error": ("处理失败", ERROR_SOFT, ERROR),
            "working": ("处理中", PRIMARY_SOFT, PRIMARY),
        }
        label, bg, fg = tone_map.get(tone, tone_map["info"])
        self.badge.configure(text=label, bg=bg, fg=fg)
        self.status_title.set(title)
        self.status_detail.set(detail)

    def update_progress(self, current: int, total: int, message: str):
        percent = (current / total * 100) if total else 0
        self.progress["value"] = percent
        self.set_status(message or "正在拆分文件", f"当前进度约 {percent:.0f}%", tone="working")

    def set_complete(self, output_dir: str, created_files: int):
        self.progress["value"] = 100
        self.set_status(
            f"拆分完成，已生成 {created_files} 个文件",
            f"输出目录：{output_dir}",
            tone="success",
        )

    def set_partial(self, output_dir: str, created_files: int, total_groups: int):
        self.progress["value"] = 100
        self.set_status(
            f"部分完成：{created_files}/{total_groups}",
            f"请查看失败明细。输出目录：{output_dir}",
            tone="warning",
        )

    def _browse_output_dir(self):
        initial_dir = self.output_dir.get() or os.path.expanduser("~")
        path = filedialog.askdirectory(
            title="选择输出目录",
            initialdir=initial_dir,
        )
        if path:
            self.output_dir.set(path)

    def get_output_dir(self) -> Optional[str]:
        value = self.output_dir.get()
        return value if value else None

    def set_output_interactive(self, enabled: bool):
        self.output_browse_btn.configure(state=NORMAL if enabled else DISABLED)

    def clear_output_dir(self):
        self.output_dir.set("")

    def set_error(self, error_msg: str):
        self.progress["value"] = 0
        self.set_status("处理失败", error_msg, tone="error")
