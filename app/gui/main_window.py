#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Main Window - Wizard style Excel Splitter GUI.
"""

import os
import threading
import tkinter as tk
from typing import Optional

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import Messagebox

from app.core.excel_processor import ExcelProcessor, SplitResult
from app.gui.components import (
    APP_BG,
    CARD_BG,
    PRIMARY,
    TEXT,
    TEXT_MUTED,
    SideNav,
    StepColumnPage,
    StepFilePage,
    StepSheetPage,
    StepSplitPage,
)


class ExcelSplitterApp(ttk.Window):
    """Main application window for Excel Splitter."""

    def __init__(self):
        super().__init__(
            title="Excel 文件拆分工具",
            themename="flatly",
            size=(840, 560),
            resizable=(False, False),
        )

        self.configure(bg=APP_BG)
        self.place_window_center()

        self.processor = ExcelProcessor()
        self.current_file: str | None = None
        self.current_sheet: str | None = None
        self.current_column: str | None = None
        self.processing = False
        self.active_job_id = 0

        self.step_titles = ["选择文件", "确认 Sheet", "选择拆分列", "执行拆分"]
        self.current_step = 0
        self.max_unlocked = 0
        self.completed_steps: set[int] = set()

        self._create_widgets()
        self._create_layout()
        self._go_to_step(0, force=True)

    def _create_widgets(self):
        self.root_container = tk.Frame(self, bg=APP_BG)

        self.topbar = tk.Frame(
            self.root_container,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground="#D7E3F8",
        )
        self.title_group = tk.Frame(self.topbar, bg=CARD_BG)
        self.title_label = tk.Label(
            self.title_group,
            text="Excel 文件拆分工具",
            bg=CARD_BG,
            fg=TEXT,
            font=("Noto Sans CJK SC", 17, "bold"),
            anchor="w",
        )
        self.subtitle_label = tk.Label(
            self.title_group,
            text="向导流程：1 选择文件 → 2 确认 Sheet → 3 选择拆分列 → 4 执行拆分",
            bg=CARD_BG,
            fg=TEXT_MUTED,
            font=("Noto Sans CJK SC", 10),
            anchor="w",
        )
        self.capability_badge = tk.Label(
            self.topbar,
            text="离线处理 · 支持 .xlsx/.xls",
            bg="#EEF4FF",
            fg=PRIMARY,
            font=("Noto Sans CJK SC", 10, "bold"),
            padx=12,
            pady=6,
        )
        self.reset_btn = ttk.Button(
            self.topbar,
            text="重置到第一步",
            bootstyle="outline-secondary",
            width=12,
            command=self._on_reset_click,
        )

        self.body = tk.Frame(self.root_container, bg=APP_BG)
        self.side_nav = SideNav(self.body, self.step_titles, on_step_click=self._go_to_step)

        self.content_host = tk.Frame(
            self.body,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground="#D7E3F8",
        )

        self.page_file = StepFilePage(self.content_host, on_file_browse=self._on_file_selected)
        self.page_sheet = StepSheetPage(self.content_host, on_sheet_selected=self._on_sheet_selected)
        self.page_column = StepColumnPage(self.content_host, on_column_selected=self._on_column_selected)
        self.page_split = StepSplitPage(self.content_host, on_output_dir_browse=self._on_output_dir_changed)

        self.pages = [self.page_file, self.page_sheet, self.page_column, self.page_split]
        for page in self.pages:
            page.set_nav_handlers(self._on_prev_click, self._on_next_click)

    def _create_layout(self):
        self.root_container.pack(fill=BOTH, expand=YES, padx=10, pady=10)

        self.topbar.pack(fill=X)
        self.title_group.pack(side=LEFT, fill=X, expand=YES, padx=14, pady=8)
        self.title_label.pack(anchor="w")
        self.subtitle_label.pack(anchor="w", pady=(2, 0))
        self.capability_badge.pack(side=RIGHT, padx=(8, 14), pady=8)
        self.reset_btn.pack(side=RIGHT, padx=(0, 8), pady=8)

        self.body.pack(fill=BOTH, expand=YES, pady=(8, 0))
        self.side_nav.pack(side=LEFT, fill=Y)
        self.content_host.pack(side=LEFT, fill=BOTH, expand=YES, padx=(8, 0))

    def _show_page(self, step_idx: int):
        for page in self.pages:
            page.pack_forget()
        self.pages[step_idx].pack(fill=BOTH, expand=YES)

    def _go_to_step(self, step_idx: int, force: bool = False):
        if not force and step_idx > self.max_unlocked:
            return
        self.current_step = step_idx
        self._show_page(step_idx)
        self._refresh_ui_state()

    def _on_prev_click(self):
        if self.current_step > 0:
            # Always allow explicit backward navigation for better usability.
            self._go_to_step(self.current_step - 1, force=True)

    def _on_next_click(self):
        if self.current_step == 0 and self.current_file:
            self._go_to_step(1)
        elif self.current_step == 1 and self.current_sheet:
            self._go_to_step(2)
        elif self.current_step == 2 and self.current_column:
            self._prepare_split_summary()
            self._go_to_step(3)
        elif self.current_step == 3:
            self._on_split_click()

    def _mark_step_done(self, step_idx: int):
        self.completed_steps.add(step_idx)
        self.max_unlocked = max(self.max_unlocked, min(step_idx + 1, 3))

    def _refresh_ui_state(self):
        self.side_nav.update_state(
            current_step=self.current_step,
            max_unlocked=self.max_unlocked,
            completed=self.completed_steps,
        )

        prev_enabled = self.current_step > 0
        self.page_file.set_nav_state(
            prev_enabled=False,
            next_enabled=bool(self.current_file) and not self.processing,
            next_text="下一步",
            next_style="primary",
        )
        self.page_sheet.set_nav_state(
            prev_enabled=prev_enabled,
            next_enabled=bool(self.current_sheet) and not self.processing,
            next_text="下一步",
            next_style="primary",
        )
        self.page_column.set_nav_state(
            prev_enabled=prev_enabled,
            next_enabled=bool(self.current_column) and not self.processing,
            next_text="下一步",
            next_style="primary",
        )
        self.page_split.set_nav_state(
            prev_enabled=prev_enabled,
            next_enabled=bool(self.current_file and self.current_sheet and self.current_column) and not self.processing,
            next_text="开始拆分",
            next_style="success",
        )
        self.reset_btn.configure(state=NORMAL)

        self.page_file.set_interactive(not self.processing)
        self.page_sheet.combo.configure(
            state="readonly" if (self.page_sheet.sheets and not self.processing) else DISABLED
        )
        self.page_column.combo.configure(
            state="readonly" if (self.page_column.columns and not self.processing) else DISABLED
        )

    def _reset_from_file(self):
        self.current_sheet = None
        self.current_column = None
        self.page_sheet.clear()
        self.page_column.clear()
        self.page_split.progress["value"] = 0
        self.page_split.set_status("等待开始", "完成前三步后即可执行拆分。", tone="info")
        self.completed_steps.discard(1)
        self.completed_steps.discard(2)
        self.completed_steps.discard(3)

    def _reset_from_sheet(self):
        self.current_column = None
        self.page_column.clear()
        self.page_split.progress["value"] = 0
        self.page_split.set_status("等待开始", "请先完成拆分列选择。", tone="info")
        self.completed_steps.discard(2)
        self.completed_steps.discard(3)

    def _on_file_selected(self, file_path: str):
        try:
            self.current_file = file_path
            self.page_file.set_file(file_path)
            self._mark_step_done(0)
            self._reset_from_file()

            sheets = self.processor.get_sheet_names(file_path)
            if not sheets:
                raise ValueError("未读取到可用工作表")
            self.page_sheet.set_sheets(sheets)
            # Keep internal state aligned with the default Sheet shown in UI.
            self.current_sheet = sheets[0]
            self.max_unlocked = max(self.max_unlocked, 1)
            self._refresh_ui_state()
            self._go_to_step(1)

            if len(sheets) == 1:
                self._on_sheet_selected(sheets[0])
        except Exception as e:
            Messagebox.show_error(title="错误", message=f"无法读取文件:\n{e}")
            self.current_file = None
            self.page_file.clear_file()
            self._reset_from_file()
            self.max_unlocked = 0
            self.completed_steps.clear()
            self._go_to_step(0, force=True)

    def _on_sheet_selected(self, sheet_name: str):
        if not self.current_file:
            return
        try:
            columns = self.processor.get_columns(self.current_file, sheet_name)
            if not columns:
                raise ValueError("所选工作表为空或无列标题")
            self.current_sheet = sheet_name
            self._mark_step_done(1)
            self._reset_from_sheet()
            self.page_column.set_columns(columns)
            self.max_unlocked = max(self.max_unlocked, 2)
            self._refresh_ui_state()
            self._go_to_step(2)
        except Exception as e:
            Messagebox.show_error(title="错误", message=f"无法读取工作表:\n{e}")
            self.current_sheet = None
            self.completed_steps.discard(1)
            self.max_unlocked = min(self.max_unlocked, 1)
            self._reset_from_sheet()
            self._refresh_ui_state()

    def _on_column_selected(self, column_name: str):
        self.current_column = column_name
        self._mark_step_done(2)
        self.max_unlocked = max(self.max_unlocked, 3)
        self._prepare_split_summary()
        self._refresh_ui_state()
        self._go_to_step(3)

    def _on_output_dir_changed(self):
        pass

    def _prepare_split_summary(self):
        if self.current_file and self.current_sheet and self.current_column:
            self.page_split.set_summary(self.current_file, self.current_sheet, self.current_column)
            if not self.page_split.get_output_dir():
                default_dir = os.path.join(os.path.dirname(self.current_file), "拆分后的文件")
                self.page_split.set_output_dir(default_dir)
            self.page_split.set_status("准备完成", "点击\u201c开始拆分\u201d执行任务。", tone="info")

    def _on_split_click(self):
        if not (self.current_file and self.current_sheet and self.current_column):
            Messagebox.show_warning(title="警告", message="请先完成前 3 步。")
            return
        if self.processing:
            return
        self.active_job_id += 1
        job_id = self.active_job_id
        output_dir = self.page_split.get_output_dir()
        self.processing = True
        self.page_split.set_status("准备开始拆分", "任务已提交，正在后台处理。", tone="working")
        self._refresh_ui_state()

        thread = threading.Thread(
            target=self._do_split,
            args=(self.current_file, self.current_sheet, self.current_column, job_id, output_dir),
            daemon=True,
        )
        thread.start()

    def _do_split(self, file_path: str, sheet_name: str, column_name: str, job_id: int, output_dir: Optional[str]):
        try:
            def on_progress(current, total, message):
                self.after(0, lambda: self._on_job_progress(job_id, current, total, message))

            result: SplitResult = self.processor.split_excel(
                file_path=file_path,
                sheet_name=sheet_name,
                column_name=column_name,
                progress_callback=on_progress,
                output_dir=output_dir,
            )
            self.after(0, lambda: self._on_split_complete(job_id, result))
        except Exception as e:
            self.after(0, lambda: self._on_split_error(job_id, str(e)))

    def _on_job_progress(self, job_id: int, current: int, total: int, message: str):
        if job_id != self.active_job_id:
            return
        self.page_split.update_progress(current, total, message)

    def _on_split_complete(self, job_id: int, result: SplitResult):
        if job_id != self.active_job_id:
            return
        self.processing = False
        self._mark_step_done(3)
        self._refresh_ui_state()

        if result.failed:
            self.page_split.set_partial(
                output_dir=result.output_dir,
                created_files=result.created_files,
                total_groups=result.total_groups,
            )
            max_lines = 8
            lines = [
                f"- {item.output_filename}（组: {item.group_key}）: {item.error}"
                for item in result.failed[:max_lines]
            ]
            if len(result.failed) > max_lines:
                lines.append(f"... 以及另外 {len(result.failed) - max_lines} 个失败项")
            Messagebox.show_warning(
                title="部分完成",
                message=(
                    "拆分已完成，但存在部分文件写入失败。\n\n"
                    f"成功生成: {result.created_files}/{result.total_groups}\n"
                    f"输出目录: {result.output_dir}\n\n"
                    "失败明细:\n" + "\n".join(lines)
                ),
            )
        else:
            self.page_split.set_complete(
                output_dir=result.output_dir,
                created_files=result.created_files,
            )
            Messagebox.show_info(
                title="完成",
                message=(
                    "拆分完成!\n\n"
                    f"生成文件数: {result.created_files}\n"
                    f"输出目录: {result.output_dir}"
                ),
            )

    def _on_split_error(self, job_id: int, error_msg: str):
        if job_id != self.active_job_id:
            return
        self.processing = False
        self._refresh_ui_state()
        self.page_split.set_error(error_msg)
        Messagebox.show_error(title="拆分失败", message=f"处理过程中发生错误:\n{error_msg}")

    def _on_reset_click(self):
        # Invalidate any running background callbacks from old split jobs.
        self.active_job_id += 1
        self.processing = False
        self.current_file = None
        self.current_sheet = None
        self.current_column = None
        self.completed_steps.clear()
        self.max_unlocked = 0
        self.page_file.clear_file()
        self.page_sheet.clear()
        self.page_column.clear()
        self.page_split.summary_text.set("等待上一步完成。")
        self.page_split.set_output_dir("")
        self.page_split.progress["value"] = 0
        self.page_split.set_status("等待开始", "完成前三步后即可执行拆分。", tone="info")
        self._go_to_step(0, force=True)
