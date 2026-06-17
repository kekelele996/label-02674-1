#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel Splitter - Main Entry Point
A GUI tool for splitting Excel files by column values
"""

import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.gui.main_window import ExcelSplitterApp


def main():
    """Application entry point"""
    print("=" * 50)
    print("  Excel Splitter - 启动中...")
    print("=" * 50)
    
    try:
        app = ExcelSplitterApp()
        print("[INFO] GUI 初始化完成")
        print("[INFO] 应用程序已启动")
        print("=" * 50)
        app.mainloop()
    except Exception as e:
        print(f"[ERROR] 启动失败: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
