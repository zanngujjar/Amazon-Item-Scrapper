"""
Data Management System for Amazon Web Scraper
Handles data storage, manipulation, and table management
"""

import pandas as pd
from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime


class DataManager:
    def __init__(self):
        self.tables: Dict[str, pd.DataFrame] = {}
        self.default_columns = [
            'url', 'title', 'price', 'rating', 'review_count',
            'availability', 'brand', 'description', 'features',
            'image_url', 'category', 'asin', 'scraped_at'
        ]

    def create_table(self, name: str, columns: Optional[List[str]] = None) -> bool:
        """Create a new data table"""
        if name in self.tables:
            return False

        if columns is None:
            columns = self.default_columns.copy()

        # Create empty DataFrame with specified columns
        self.tables[name] = pd.DataFrame(columns=columns)
        return True

    def delete_table(self, name: str) -> bool:
        """Delete a data table"""
        if name in self.tables:
            del self.tables[name]
            return True
        return False

    def clear_table(self, name: str) -> bool:
        """Clear all data from a table"""
        if name in self.tables:
            columns = self.tables[name].columns.tolist()
            self.tables[name] = pd.DataFrame(columns=columns)
            return True
        return False

    def get_table_names(self) -> List[str]:
        """Get list of all table names"""
        return list(self.tables.keys())

    def get_table_data(self, name: str) -> pd.DataFrame:
        """Get data from a specific table"""
        if name in self.tables:
            return self.tables[name].copy()
        return pd.DataFrame()

    def add_data(self, table_name: str, data: Dict[str, Any]) -> bool:
        """Add a single row of data to a table"""
        if table_name not in self.tables:
            return False

        try:
            # Create DataFrame from the data
            new_row = pd.DataFrame([data])

            # Ensure all required columns exist
            table_columns = self.tables[table_name].columns.tolist()
            for col in table_columns:
                if col not in new_row.columns:
                    new_row[col] = "N/A"

            # Reorder columns to match table structure
            new_row = new_row[table_columns]

            # Check for duplicates based on URL
            if 'url' in data and not self.tables[table_name].empty:
                if data['url'] in self.tables[table_name]['url'].values:
                    # Update existing row instead of adding duplicate
                    mask = self.tables[table_name]['url'] == data['url']
                    for col in new_row.columns:
                        self.tables[table_name].loc[mask, col] = new_row[col].iloc[0]
                    return True

            # Add new row
            self.tables[table_name] = pd.concat([self.tables[table_name], new_row],
                                              ignore_index=True)
            return True

        except Exception as e:
            print(f"Error adding data: {str(e)}")
            return False

    def add_multiple_data(self, table_name: str, data_list: List[Dict[str, Any]]) -> bool:
        """Add multiple rows of data to a table"""
        if table_name not in self.tables:
            return False

        try:
            for data in data_list:
                self.add_data(table_name, data)
            return True

        except Exception as e:
            print(f"Error adding multiple data: {str(e)}")
            return False

    def update_row(self, table_name: str, row_index: int, data: Dict[str, Any]) -> bool:
        """Update a specific row in a table"""
        if table_name not in self.tables:
            return False

        if row_index >= len(self.tables[table_name]):
            return False

        try:
            for column, value in data.items():
                if column in self.tables[table_name].columns:
                    self.tables[table_name].loc[row_index, column] = value
            return True

        except Exception as e:
            print(f"Error updating row: {str(e)}")
            return False

    def delete_row(self, table_name: str, row_index: int) -> bool:
        """Delete a specific row from a table"""
        if table_name not in self.tables:
            return False

        if row_index >= len(self.tables[table_name]):
            return False

        try:
            self.tables[table_name] = self.tables[table_name].drop(row_index).reset_index(drop=True)
            return True

        except Exception as e:
            print(f"Error deleting row: {str(e)}")
            return False

    def search_table(self, table_name: str, search_term: str, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """Search for rows containing the search term"""
        if table_name not in self.tables:
            return pd.DataFrame()

        data = self.tables[table_name]
        if data.empty:
            return pd.DataFrame()

        search_columns = columns if columns else data.columns.tolist()

        # Create boolean mask for rows containing search term
        mask = pd.Series([False] * len(data))

        for col in search_columns:
            if col in data.columns:
                col_mask = data[col].astype(str).str.contains(search_term, case=False, na=False)
                mask = mask | col_mask

        return data[mask].copy()

    def filter_table(self, table_name: str, filters: Dict[str, Any]) -> pd.DataFrame:
        """Filter table based on column values"""
        if table_name not in self.tables:
            return pd.DataFrame()

        data = self.tables[table_name]
        if data.empty:
            return pd.DataFrame()

        filtered_data = data.copy()

        for column, value in filters.items():
            if column in filtered_data.columns:
                if isinstance(value, str):
                    # String contains filter
                    mask = filtered_data[column].astype(str).str.contains(value, case=False, na=False)
                    filtered_data = filtered_data[mask]
                else:
                    # Exact match filter
                    filtered_data = filtered_data[filtered_data[column] == value]

        return filtered_data

    def sort_table(self, table_name: str, column: str, ascending: bool = True) -> pd.DataFrame:
        """Sort table by a specific column"""
        if table_name not in self.tables:
            return pd.DataFrame()

        data = self.tables[table_name]
        if data.empty or column not in data.columns:
            return data.copy()

        return data.sort_values(by=column, ascending=ascending).reset_index(drop=True)

    def get_table_stats(self, table_name: str) -> Dict[str, Any]:
        """Get statistics about a table"""
        if table_name not in self.tables:
            return {}

        data = self.tables[table_name]

        stats = {
            'total_rows': len(data),
            'total_columns': len(data.columns),
            'columns': data.columns.tolist(),
            'empty_cells': data.isnull().sum().sum(),
            'duplicate_urls': 0
        }

        if not data.empty:
            # Check for duplicate URLs
            if 'url' in data.columns:
                stats['duplicate_urls'] = data['url'].duplicated().sum()

            # Column-specific stats
            stats['column_stats'] = {}
            for col in data.columns:
                col_stats = {
                    'non_null_count': data[col].count(),
                    'null_count': data[col].isnull().sum(),
                    'unique_count': data[col].nunique()
                }

                # Add type-specific stats
                if data[col].dtype in ['float64', 'int64']:
                    col_stats.update({
                        'mean': data[col].mean(),
                        'min': data[col].min(),
                        'max': data[col].max()
                    })

                stats['column_stats'][col] = col_stats

        return stats

    def rename_table(self, old_name: str, new_name: str) -> bool:
        """Rename a table"""
        if old_name not in self.tables or new_name in self.tables:
            return False

        self.tables[new_name] = self.tables.pop(old_name)
        return True

    def copy_table(self, source_name: str, dest_name: str) -> bool:
        """Copy a table to a new table"""
        if source_name not in self.tables or dest_name in self.tables:
            return False

        self.tables[dest_name] = self.tables[source_name].copy()
        return True

    def merge_tables(self, table1_name: str, table2_name: str, result_name: str) -> bool:
        """Merge two tables into a new table"""
        if (table1_name not in self.tables or
            table2_name not in self.tables or
            result_name in self.tables):
            return False

        try:
            data1 = self.tables[table1_name]
            data2 = self.tables[table2_name]

            # Combine tables
            merged_data = pd.concat([data1, data2], ignore_index=True)

            # Remove duplicates based on URL if column exists
            if 'url' in merged_data.columns:
                merged_data = merged_data.drop_duplicates(subset=['url'], keep='first')

            self.tables[result_name] = merged_data
            return True

        except Exception as e:
            print(f"Error merging tables: {str(e)}")
            return False

    def export_table_data(self, table_name: str) -> Optional[pd.DataFrame]:
        """Export table data for external use"""
        if table_name in self.tables:
            return self.tables[table_name].copy()
        return None

    def import_table_data(self, table_name: str, data: pd.DataFrame) -> bool:
        """Import data into a table"""
        try:
            # Ensure required columns exist
            for col in self.default_columns:
                if col not in data.columns:
                    data[col] = "N/A"

            self.tables[table_name] = data.copy()
            return True

        except Exception as e:
            print(f"Error importing data: {str(e)}")
            return False

    def get_unique_values(self, table_name: str, column: str) -> List[str]:
        """Get unique values from a column"""
        if table_name not in self.tables or column not in self.tables[table_name].columns:
            return []

        unique_vals = self.tables[table_name][column].dropna().unique().tolist()
        return [str(val) for val in unique_vals if str(val) != "N/A"]

    def validate_data(self, data: Dict[str, Any]) -> Dict[str, str]:
        """Validate data before adding to table"""
        errors = {}

        # Check required fields
        required_fields = ['url', 'title']
        for field in required_fields:
            if field not in data or not data[field] or data[field] == "N/A":
                errors[field] = f"{field} is required"

        # Validate URL format
        if 'url' in data and data['url']:
            if not data['url'].startswith(('http://', 'https://')):
                errors['url'] = "URL must start with http:// or https://"

        # Validate price format
        if 'price' in data and data['price'] and data['price'] != "N/A":
            if not data['price'].startswith('$'):
                errors['price'] = "Price should start with $"

        return errors