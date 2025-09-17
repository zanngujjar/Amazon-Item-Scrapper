"""
Excel Export Functionality for Amazon Web Scraper
Handles exporting data to Excel formats
"""

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
from typing import Optional, Dict, Any, List
import os
from datetime import datetime


class ExcelExporter:
    def __init__(self):
        self.default_style = {
            'header_font': Font(bold=True, color="FFFFFF"),
            'header_fill': PatternFill(start_color="366092", end_color="366092", fill_type="solid"),
            'border': Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            ),
            'alignment': Alignment(horizontal='left', vertical='center', wrap_text=True)
        }

    def export_to_excel(self, data: pd.DataFrame, filename: str, **kwargs) -> bool:
        """Export DataFrame to Excel file with formatting"""
        try:
            if data.empty:
                raise ValueError("No data to export")

            # Create workbook and worksheet
            wb = Workbook()
            ws = wb.active
            ws.title = kwargs.get('sheet_name', 'Amazon_Data')

            # Apply data and formatting
            self._write_data_to_worksheet(ws, data, **kwargs)
            self._apply_formatting(ws, data, **kwargs)

            # Save the file
            wb.save(filename)
            return True

        except Exception as e:
            raise Exception(f"Excel export failed: {str(e)}")

    def export_multiple_tables(self, tables_data: Dict[str, pd.DataFrame], filename: str, **kwargs) -> bool:
        """Export multiple tables to separate worksheets in one Excel file"""
        try:
            if not tables_data:
                raise ValueError("No data to export")

            wb = Workbook()

            # Remove default worksheet
            wb.remove(wb.active)

            for table_name, data in tables_data.items():
                if not data.empty:
                    # Create worksheet for each table
                    ws = wb.create_sheet(title=self._sanitize_sheet_name(table_name))
                    self._write_data_to_worksheet(ws, data, **kwargs)
                    self._apply_formatting(ws, data, **kwargs)

            # If no sheets were created, create a default one
            if not wb.worksheets:
                ws = wb.create_sheet(title="No_Data")
                ws.cell(row=1, column=1, value="No data available")

            wb.save(filename)
            return True

        except Exception as e:
            raise Exception(f"Multi-table export failed: {str(e)}")

    def _write_data_to_worksheet(self, ws, data: pd.DataFrame, **kwargs):
        """Write data to worksheet"""
        include_index = kwargs.get('include_index', False)

        # Write headers
        start_row = kwargs.get('start_row', 1)
        start_col = kwargs.get('start_col', 1)

        # Column headers
        col_offset = 0
        if include_index:
            ws.cell(row=start_row, column=start_col, value=data.index.name or "Index")
            col_offset = 1

        for col_idx, column in enumerate(data.columns):
            ws.cell(row=start_row, column=start_col + col_offset + col_idx, value=str(column))

        # Write data rows
        for row_idx, (index, row) in enumerate(data.iterrows()):
            excel_row = start_row + 1 + row_idx

            col_idx = 0
            if include_index:
                ws.cell(row=excel_row, column=start_col, value=index)
                col_idx = 1

            for data_col_idx, (column, value) in enumerate(row.items()):
                cell = ws.cell(row=excel_row, column=start_col + col_idx + data_col_idx)

                # Handle different data types
                if pd.isna(value):
                    cell.value = ""
                elif isinstance(value, (int, float)):
                    cell.value = value
                else:
                    cell.value = str(value)

    def _apply_formatting(self, ws, data: pd.DataFrame, **kwargs):
        """Apply formatting to the worksheet"""
        include_index = kwargs.get('include_index', False)
        start_row = kwargs.get('start_row', 1)
        start_col = kwargs.get('start_col', 1)

        num_cols = len(data.columns) + (1 if include_index else 0)
        num_rows = len(data) + 1  # +1 for header

        # Format headers
        header_range = f"{get_column_letter(start_col)}{start_row}:{get_column_letter(start_col + num_cols - 1)}{start_row}"
        for cell in ws[header_range][0]:
            cell.font = self.default_style['header_font']
            cell.fill = self.default_style['header_fill']
            cell.border = self.default_style['border']
            cell.alignment = self.default_style['alignment']

        # Format data cells
        for row in range(start_row + 1, start_row + num_rows):
            for col in range(start_col, start_col + num_cols):
                cell = ws.cell(row=row, column=col)
                cell.border = self.default_style['border']
                cell.alignment = self.default_style['alignment']

        # Auto-adjust column widths
        self._auto_adjust_columns(ws, data, start_col, include_index)

        # Create table if requested
        if kwargs.get('create_table', True):
            self._create_table(ws, data, start_row, start_col, include_index)

    def _auto_adjust_columns(self, ws, data: pd.DataFrame, start_col: int, include_index: bool):
        """Auto-adjust column widths based on content"""
        col_idx = start_col

        if include_index:
            # Index column
            max_width = max(len(str(data.index.name or "Index")),
                          max(len(str(idx)) for idx in data.index) if not data.empty else 0)
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max_width + 2, 50)
            col_idx += 1

        # Data columns
        for column in data.columns:
            if not data.empty:
                max_width = max(
                    len(str(column)),
                    max(len(str(value)) for value in data[column] if pd.notna(value)) if not data[column].isna().all() else 0
                )
            else:
                max_width = len(str(column))

            # Set reasonable width limits
            width = min(max(max_width + 2, 10), 50)
            ws.column_dimensions[get_column_letter(col_idx)].width = width
            col_idx += 1

    def _create_table(self, ws, data: pd.DataFrame, start_row: int, start_col: int, include_index: bool):
        """Create an Excel table for better data management"""
        if data.empty:
            return

        num_cols = len(data.columns) + (1 if include_index else 0)
        num_rows = len(data) + 1  # +1 for header

        # Define table range
        table_range = f"{get_column_letter(start_col)}{start_row}:{get_column_letter(start_col + num_cols - 1)}{start_row + num_rows - 1}"

        # Create table
        table = Table(displayName="AmazonData", ref=table_range)

        # Apply table style
        style = TableStyleInfo(
            name="TableStyleMedium9",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False
        )
        table.tableStyleInfo = style

        ws.add_table(table)

    def _sanitize_sheet_name(self, name: str) -> str:
        """Sanitize sheet name for Excel compatibility"""
        # Excel sheet names cannot contain: / \ ? * [ ]
        # and must be 31 characters or less
        invalid_chars = ['/', '\\', '?', '*', '[', ']']
        sanitized = name

        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')

        return sanitized[:31]  # Limit to 31 characters

    def export_with_custom_formatting(self, data: pd.DataFrame, filename: str,
                                    formatting_config: Dict[str, Any]) -> bool:
        """Export with custom formatting configuration"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = formatting_config.get('sheet_name', 'Amazon_Data')

            # Write data
            self._write_data_to_worksheet(ws, data, **formatting_config)

            # Apply custom formatting
            if 'column_styles' in formatting_config:
                self._apply_column_styles(ws, data, formatting_config['column_styles'])

            if 'conditional_formatting' in formatting_config:
                self._apply_conditional_formatting(ws, data, formatting_config['conditional_formatting'])

            # Apply general formatting
            self._apply_formatting(ws, data, **formatting_config)

            wb.save(filename)
            return True

        except Exception as e:
            raise Exception(f"Custom format export failed: {str(e)}")

    def _apply_column_styles(self, ws, data: pd.DataFrame, column_styles: Dict[str, Dict]):
        """Apply specific styles to columns"""
        start_row = 2  # Assuming row 1 is header

        for column, style_config in column_styles.items():
            if column in data.columns:
                col_idx = list(data.columns).index(column) + 1
                col_letter = get_column_letter(col_idx)

                for row in range(start_row, start_row + len(data)):
                    cell = ws[f"{col_letter}{row}"]

                    if 'font' in style_config:
                        cell.font = Font(**style_config['font'])
                    if 'fill' in style_config:
                        cell.fill = PatternFill(**style_config['fill'])
                    if 'number_format' in style_config:
                        cell.number_format = style_config['number_format']

    def _apply_conditional_formatting(self, ws, data: pd.DataFrame, conditions: List[Dict]):
        """Apply conditional formatting rules"""
        from openpyxl.formatting.rule import Rule
        from openpyxl.styles.differential import DifferentialStyle

        for condition in conditions:
            column = condition.get('column')
            if column and column in data.columns:
                col_idx = list(data.columns).index(column) + 1
                col_letter = get_column_letter(col_idx)
                range_str = f"{col_letter}2:{col_letter}{len(data) + 1}"

                # Create differential style
                diff_style = DifferentialStyle()
                if 'font' in condition:
                    diff_style.font = Font(**condition['font'])
                if 'fill' in condition:
                    diff_style.fill = PatternFill(**condition['fill'])

                # Create rule
                rule = Rule(type="expression", dxf=diff_style)
                rule.formula = [condition.get('formula', 'TRUE')]

                ws.conditional_formatting.add(range_str, rule)

    def create_summary_report(self, tables_data: Dict[str, pd.DataFrame], filename: str) -> bool:
        """Create a summary report with statistics and charts"""
        try:
            wb = Workbook()
            wb.remove(wb.active)

            # Create summary sheet
            summary_ws = wb.create_sheet("Summary")
            self._create_summary_sheet(summary_ws, tables_data)

            # Create individual data sheets
            for table_name, data in tables_data.items():
                if not data.empty:
                    ws = wb.create_sheet(self._sanitize_sheet_name(table_name))
                    self._write_data_to_worksheet(ws, data)
                    self._apply_formatting(ws, data, create_table=True)

            wb.save(filename)
            return True

        except Exception as e:
            raise Exception(f"Summary report creation failed: {str(e)}")

    def _create_summary_sheet(self, ws, tables_data: Dict[str, pd.DataFrame]):
        """Create summary sheet with statistics"""
        ws.cell(1, 1, "Amazon Scraper Summary Report")
        ws.cell(1, 1).font = Font(bold=True, size=16)

        ws.cell(2, 1, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        row = 4
        for table_name, data in tables_data.items():
            ws.cell(row, 1, f"Table: {table_name}")
            ws.cell(row, 1).font = Font(bold=True)
            row += 1

            if not data.empty:
                ws.cell(row, 2, f"Total Products: {len(data)}")
                row += 1

                if 'price' in data.columns:
                    prices = data['price'].str.replace('$', '').str.replace(',', '')
                    numeric_prices = pd.to_numeric(prices, errors='coerce').dropna()
                    if not numeric_prices.empty:
                        ws.cell(row, 2, f"Average Price: ${numeric_prices.mean():.2f}")
                        row += 1
                        ws.cell(row, 2, f"Price Range: ${numeric_prices.min():.2f} - ${numeric_prices.max():.2f}")
                        row += 1

                if 'rating' in data.columns:
                    ratings = pd.to_numeric(data['rating'], errors='coerce').dropna()
                    if not ratings.empty:
                        ws.cell(row, 2, f"Average Rating: {ratings.mean():.1f}")
                        row += 1
            else:
                ws.cell(row, 2, "No data")
                row += 1

            row += 1

    def get_export_formats(self) -> List[str]:
        """Get list of supported export formats"""
        return ['.xlsx', '.csv', '.json']

    def export_to_csv(self, data: pd.DataFrame, filename: str) -> bool:
        """Export DataFrame to CSV file"""
        try:
            data.to_csv(filename, index=False, encoding='utf-8')
            return True
        except Exception as e:
            raise Exception(f"CSV export failed: {str(e)}")

    def export_to_json(self, data: pd.DataFrame, filename: str) -> bool:
        """Export DataFrame to JSON file"""
        try:
            data.to_json(filename, orient='records', indent=2)
            return True
        except Exception as e:
            raise Exception(f"JSON export failed: {str(e)}")