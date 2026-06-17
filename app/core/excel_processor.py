#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Excel Processor - Core logic for reading and splitting Excel files
"""

import os
import re
from dataclasses import dataclass
from typing import Callable, List, Optional

import pandas as pd


@dataclass(frozen=True)
class SplitFailure:
    """Represents a failed split output for a specific group."""

    group_key: str
    output_filename: str
    error: str


@dataclass(frozen=True)
class SplitResult:
    """Result of a split operation."""

    output_dir: str
    total_groups: int
    created_files: int
    failed: List[SplitFailure]


class ExcelProcessor:
    """Handles all Excel file operations"""
    
    def __init__(self):
        self.supported_extensions = ['.xlsx', '.xls']
        
    def validate_file(self, file_path: str) -> bool:
        """
        Validate that the file exists and has a supported extension
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            True if valid, raises exception otherwise
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
            
        ext = os.path.splitext(file_path)[1].lower()
        if ext not in self.supported_extensions:
            raise ValueError(f"不支持的文件格式: {ext}")
            
        return True
        
    def get_sheet_names(self, file_path: str) -> List[str]:
        """
        Get list of sheet names from an Excel file
        
        Args:
            file_path: Path to the Excel file
            
        Returns:
            List of sheet names
        """
        self.validate_file(file_path)
        
        try:
            excel_file = pd.ExcelFile(file_path)
            return excel_file.sheet_names
        except Exception as e:
            raise IOError(f"无法读取文件: {str(e)}")
            
    def get_columns(self, file_path: str, sheet_name: str) -> List[str]:
        """
        Get list of column names from a specific sheet
        
        Args:
            file_path: Path to the Excel file
            sheet_name: Name of the sheet to read
            
        Returns:
            List of column names (first row values)
        """
        self.validate_file(file_path)
        
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name, nrows=0)
            return df.columns.tolist()
        except Exception as e:
            raise IOError(f"无法读取工作表 '{sheet_name}': {str(e)}")
            
    def split_excel(
        self,
        file_path: str,
        sheet_name: str,
        column_name: str,
        output_dir: Optional[str] = None,
        progress_callback: Optional[Callable[[int, int, str], None]] = None
    ) -> SplitResult:
        """
        Split Excel file by column values
        
        Args:
            file_path: Path to the Excel file
            sheet_name: Name of the sheet to process
            column_name: Column to split by
            output_dir: Optional output directory. If not provided, uses the same directory as the input file.
            progress_callback: Optional callback for progress updates (current, total, message)
            
        Returns:
            SplitResult with output directory, counts and failures
        """
        self.validate_file(file_path)
        
        # Read the entire sheet
        if progress_callback:
            progress_callback(0, 100, "正在读取文件...")
            
        try:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
        except Exception as e:
            raise IOError(f"无法读取工作表: {str(e)}")
            
        # Validate column exists
        if column_name not in df.columns:
            raise ValueError(f"列 '{column_name}' 不存在于工作表中")
            
        if progress_callback:
            progress_callback(10, 100, "正在分析数据...")
            
        # Get unique values in the split column (include NaN as a group)
        unique_values = df[column_name].unique().tolist()
        if len(unique_values) == 0:
            raise ValueError("工作表中没有可处理的数据")
            
        # Determine output directory
        if output_dir:
            resolved_output_dir = output_dir
        else:
            file_dir = os.path.dirname(file_path)
            resolved_output_dir = os.path.join(file_dir, "拆分后的文件")
        os.makedirs(resolved_output_dir, exist_ok=True)
        
        if progress_callback:
            progress_callback(15, 100, f"发现 {len(unique_values)} 个不同值...")
            
        # Split and save files
        total_files = len(unique_values)
        created_files = 0
        failed: List[SplitFailure] = []
        used_filenames: set[str] = set()
        
        for i, value in enumerate(unique_values):
            # Filter rows for this value (special handling for NaN)
            if pd.isna(value):
                subset = df[df[column_name].isna()]
                display_key = "空值"
            else:
                subset = df[df[column_name] == value]
                display_key = str(value)
            
            # Generate safe filename
            safe_filename = self._sanitize_filename(display_key)
            output_filename = self._make_unique_filename(safe_filename, used_filenames)
            used_filenames.add(output_filename)
            output_path = os.path.join(resolved_output_dir, output_filename)
            
            # Save to Excel
            try:
                subset.to_excel(output_path, index=False, engine='openpyxl')
                created_files += 1
            except Exception as e:
                failed.append(
                    SplitFailure(
                        group_key=display_key,
                        output_filename=output_filename,
                        error=str(e),
                    )
                )
                continue
                
            # Update progress
            if progress_callback:
                progress = 15 + int((i + 1) / total_files * 85)
                progress_callback(
                    progress, 
                    100, 
                    f"正在处理: {safe_filename} ({i + 1}/{total_files})"
                )
                
        if progress_callback:
            if failed:
                progress_callback(100, 100, f"处理完成（部分成功: {created_files}/{total_files}）")
            else:
                progress_callback(100, 100, "处理完成!")
            
        return SplitResult(
            output_dir=resolved_output_dir,
            total_groups=total_files,
            created_files=created_files,
            failed=failed,
        )
        
    def _sanitize_filename(self, filename: str) -> str:
        """
        Remove invalid characters from filename
        
        Args:
            filename: Original filename
            
        Returns:
            Sanitized filename safe for file systems
        """
        # Remove or replace invalid characters
        invalid_chars = r'[<>:"/\\|?*\x00-\x1f]'
        sanitized = re.sub(invalid_chars, '_', filename)
        
        # Trim whitespace and dots
        sanitized = sanitized.strip('. ')
        
        # Limit length
        if len(sanitized) > 200:
            sanitized = sanitized[:200]
            
        # Handle empty result
        if not sanitized:
            sanitized = "未命名"
            
        return sanitized

    def _make_unique_filename(self, base_name: str, used_filenames: set[str]) -> str:
        """
        Ensure output filename does not collide in current split run.

        Args:
            base_name: sanitized base name without extension
            used_filenames: set of already used filenames (with extension)

        Returns:
            A unique filename with .xlsx extension
        """
        candidate = f"{base_name}.xlsx"
        if candidate not in used_filenames:
            return candidate

        idx = 2
        while True:
            candidate = f"{base_name}_{idx}.xlsx"
            if candidate not in used_filenames:
                return candidate
            idx += 1
