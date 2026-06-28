"""
Excel File Handler for Inventory Optimization System
Handles import/export of inventory data in Excel format.
"""

from typing import Dict, Any, List, Optional
from ..base import BaseFileHandler
import logging
import os

logger = logging.getLogger(__name__)

# Try to import Excel libraries
try:
    import openpyxl
    from openpyxl.utils import get_column_letter
    EXCEL_AVAILABLE = True
except ImportError:
    EXCEL_AVAILABLE = False
    logger.warning("openpyxl not installed. Excel functionality will be limited.")

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logger.warning("pandas not installed. Some Excel functionality may be limited.")


class ExcelFileHandler(BaseFileHandler):
    """
    Excel file handler for inventory data import/export.
    Supports reading and writing inventory-related Excel files.
    """

    def __init__(self, file_path: str):
        """
        Initialize Excel file handler.

        Args:
            file_path: Path to the Excel file
        """
        super().__init__(file_path)
        
        if not EXCEL_AVAILABLE:
            logger.warning("Excel handler initialized but openpyxl is not available")

    def read(self) -> Optional[List[Dict[str, Any]]]:
        """
        Read inventory data from Excel file.

        Returns:
            List[Dict]: List of dictionaries representing Excel rows or None if error
        """
        if not EXCEL_AVAILABLE:
            logger.error("Cannot read Excel file: openpyxl not installed")
            return None

        try:
            # Load workbook
            workbook = openpyxl.load_workbook(self.file_path, read_only=True, data_only=True)
            
            # Get the first worksheet or specified sheet
            worksheet = workbook.active
            
            # Get header row (first row)
            header = []
            for cell in worksheet[1]:  # First row
                header.append(str(cell.value).strip() if cell.value is not None else "")
            
            # Check if we have valid headers
            if not header or all(not h for h in header):
                logger.error(f"Excel file {self.file_path} has no valid header row")
                workbook.close()
                return None
            
            # Read data rows
            data = []
            for row in worksheet.iter_rows(min_row=2, values_only=True):  # Start from second row
                # Skip empty rows
                if all(cell is None for cell in row):
                    continue
                
                # Create dictionary from header and row values
                row_dict = {}
                for i, header_cell in enumerate(header):
                    if i < len(row):
                        value = row[i]
                        # Convert None to appropriate default based on header name
                        if value is None:
                            # Try to infer appropriate default
                            header_lower = header_cell.lower()
                            if any(num_word in header_lower for num_word in ['cost', 'price', 'amount', 'value', 'qty', 'quantity', 'rate', 'percent']):
                                value = 0.0
                            elif any(id_word in header_lower for id_word in ['id', 'code', 'number', 'key']):
                                value = ""
                            elif any(date_word in header_lower for date_word in ['date', 'time', 'day']):
                                value = None
                            else:
                                value = ""
                        row_dict[header_cell] = value
                
                # Only add row if it has meaningful data
                if any(v is not None and v != "" for v in row_dict.values() if isinstance(v, str)):
                    data.append(row_dict)
            
            workbook.close()
            
            logger.info(f"Successfully read {len(data)} rows from Excel file {self.file_path}")
            return data if data else None
            
        except Exception as e:
            logger.error(f"Error reading Excel file {self.file_path}: {e}")
            return None

    def write(self, data: List[Dict[str, Any]]) -> bool:
        """
        Write inventory data to Excel file.

        Args:
            data: List of dictionaries to write as Excel rows

        Returns:
            bool: True if write successful, False otherwise
        """
        if not EXCEL_AVAILABLE:
            logger.error("Cannot write Excel file: openpyxl not installed")
            return False

        try:
            if not data:
                logger.warning("No data to write to Excel file")
                return False

            # Create workbook and worksheet
            workbook = openpyxl.Workbook()
            worksheet = workbook.active
            worksheet.title = "Inventory Data"

            # Determine headers from the first item or union of all keys
            if data:
                # Get all unique keys from all dictionaries
                all_keys = set()
                for item in data:
                    if isinstance(item, dict):
                        all_keys.update(item.keys())
                
                # Sort headers for consistent ordering
                headers = sorted(list(all_keys))
            else:
                headers = []

            # Write header row
            for col_idx, header in enumerate(headers, 1):
                cell = worksheet.cell(row=1, column=col_idx, value=header)
                # Make header bold
                from openpyxl.styles import Font
                cell.font = Font(bold=True)

            # Write data rows
            for row_idx, row_data in enumerate(data, 2):  # Start from row 2
                if not isinstance(row_data, dict):
                    logger.warning(f"Skipping non-dict item at index {row_idx-2}")
                    continue
                
                for col_idx, header in enumerate(headers, 1):
                    value = row_data.get(header, "")
                    worksheet.cell(row=row_idx, column=col_idx, value=value)

            # Adjust column widths
            for col_idx, header in enumerate(headers, 1):
                # Calculate approximate width based on header and data
                max_length = len(str(header))
                for row_data in data:
                    if isinstance(row_data, dict):
                        value = str(row_data.get(header, ""))
                        max_length = max(max_length, len(value))
                
                # Set width with some padding
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[get_column_letter(col_idx)].width = adjusted_width

            # Ensure directory exists
            os.makedirs(os.path.dirname(self.file_path) if os.path.dirname(self.file_path) else '.', exist_ok=True)
            
            # Save workbook
            workbook.save(self.file_path)
            
            logger.info(f"Successfully wrote {len(data)} rows to Excel file {self.file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error writing Excel file {self.file_path}: {e}")
            return False

    def validate_format(self) -> bool:
        """
        Validate that the Excel file has expected inventory structure.

        Returns:
            bool: True if format is valid, False otherwise
        """
        if not EXCEL_AVAILABLE:
            logger.error("Cannot validate Excel format: openpyxl not installed")
            return False

        try:
            # Load workbook in read-only mode
            workbook = openpyxl.load_workbook(self.file_path, read_only=True)
            worksheet = workbook.active
            
            # Check if we have at least a header row
            if worksheet.max_row < 1:
                logger.error(f"Excel file {self.file_path} has no rows")
                workbook.close()
                return False
            
            # Read header row
            header = []
            for cell in worksheet[1]:
                header_value = str(cell.value).strip() if cell.value is not None else ""
                header.append(header_value)
            
            # Check if we have meaningful headers
            if not header or all(not h for h in header):
                logger.error(f"Excel file {self.file_path} has no valid header row")
                workbook.close()
                return False
            
            # Check for common inventory columns in header
            header_lower = [h.lower() for h in header]
            inventory_indicators = [
                'item', 'product', 'sku', 'id', 'code',
                'description', 'name', 'title',
                'quantity', 'stock', 'qty', 'amount',
                'cost', 'price', 'value', 'unit_cost',
                'lead', 'time', 'delivery',
                'demand', 'forecast',
                'category', 'type', 'class',
                'location', 'warehouse', 'bin',
                'supplier', 'vendor'
            ]
            
            has_inventory_column = any(
                any(indicator in h for indicator in inventory_indicators)
                for h in header_lower
            )
            
            if not has_inventory_column:
                logger.warning(f"Excel file {self.file_path} may not contain inventory data")
                # Not necessarily invalid - could be other type of data
            
            # Check if we have data rows
            if worksheet.max_row < 2:
                logger.warning(f"Excel file {self.file_path} has header but no data rows")
                # Still valid - could be template
            
            workbook.close()
            return True
            
        except Exception as e:
            logger.error(f"Error validating Excel format for {self.file_path}: {e}")
            return False

    def read_inventory_sheet(self, sheet_name: Optional[str] = None) -> Optional[List[Dict[str, Any]]]:
        """
        Read inventory data from a specific Excel sheet.

        Args:
            sheet_name: Name of the sheet to read (uses active sheet if None)

        Returns:
            List[Dict]: List of dictionaries representing sheet rows or None if error
        """
        if not EXCEL_AVAILABLE:
            logger.error("Cannot read Excel sheet: openpyxl not installed")
            return None

        try:
            # Load workbook
            workbook = openpyxl.load_workbook(self.file_path, read_only=True, data_only=True)
            
            # Get worksheet
            if sheet_name:
                if sheet_name not in workbook.sheetnames:
                    logger.error(f"Sheet '{sheet_name}' not found in {self.file_path}")
                    workbook.close()
                    return None
                worksheet = workbook[sheet_name]
            else:
                worksheet = workbook.active
            
            # Get header row
            header = []
            for cell in worksheet[1]:
                header.append(str(cell.value).strip() if cell.value is not None else "")
            
            # Check if we have valid headers
            if not header or all(not h for h in header):
                logger.error(f"Excel sheet has no valid header row")
                workbook.close()
                return None
            
            # Read data rows
            data = []
            for row in worksheet.iter_rows(min_row=2, values_only=True):
                # Skip empty rows
                if all(cell is None for cell in row):
                    continue
                
                # Create dictionary from header and row values
                row_dict = {}
                for i, header_cell in enumerate(header):
                    if i < len(row):
                        value = row[i]
                        # Handle None values
                        if value is None:
                            header_lower = header_cell.lower()
                            if any(num_word in header_lower for num_word in ['cost', 'price', 'amount', 'value', 'qty', 'quantity', 'rate', 'percent']):
                                value = 0.0
                            elif any(id_word in header_lower for id_word in ['id', 'code', 'number', 'key']):
                                value = ""
                            elif any(date_word in header_lower for date_word in ['date', 'time', 'day']):
                                value = None
                            else:
                                value = ""
                        row_dict[header_cell] = value
                
                # Only add row if it has meaningful data
                if any(v is not None and v != "" for v in row_dict.values() if isinstance(v, str)):
                    data.append(row_dict)
            
            workbook.close()
            
            logger.info(f"Successfully read {len(data)} rows from Excel sheet '{worksheet.title}'")
            return data if data else None
            
        except Exception as e:
            logger.error(f"Error reading Excel sheet from {self.file_path}: {e}")
            return None

    def write_inventory_sheet(self, data: List[Dict[str, Any]], sheet_name: str = "Inventory") -> bool:
        """
        Write inventory data to a specific Excel sheet.

        Args:
            data: List of dictionaries to write as Excel rows
            sheet_name: Name of the sheet to create/write

        Returns:
            bool: True if write successful, False otherwise
        """
        if not EXCEL_AVAILABLE:
            logger.error("Cannot write Excel sheet: openpyxl not installed")
            return False

        try:
            if not data:
                logger.warning("No data to write to Excel sheet")
                return False

            # Load existing workbook or create new one
            if os.path.exists(self.file_path):
                try:
                    workbook = openpyxl.load_workbook(self.file_path)
                except Exception:
                    # If file is corrupted or not a valid Excel file, create new
                    workbook = openpyxl.Workbook()
            else:
                workbook = openpyxl.Workbook()
            
            # Remove existing sheet with same name if it exists
            if sheet_name in workbook.sheetnames:
                std = workbook[sheet_name]
                workbook.remove(std)
            
            # Create new worksheet
            worksheet = workbook.create_sheet(title=sheet_name)

            # Determine headers
            if data:
                all_keys = set()
                for item in data:
                    if isinstance(item, dict):
                        all_keys.update(item.keys())
                headers = sorted(list(all_keys))
            else:
                headers = []

            # Write header row
            for col_idx, header in enumerate(headers, 1):
                cell = worksheet.cell(row=1, column=col_idx, value=header)
                # Make header bold
                from openpyxl.styles import Font
                cell.font = Font(bold=True)

            # Write data rows
            for row_idx, row_data in enumerate(data, 2):  # Start from row 2
                if not isinstance(row_data, dict):
                    logger.warning(f"Skipping non-dict item at index {row_idx-2}")
                    continue
                
                for col_idx, header in enumerate(headers, 1):
                    value = row_data.get(header, "")
                    worksheet.cell(row=row_idx, column=col_idx, value=value)

            # Adjust column widths
            for col_idx, header in enumerate(headers, 1):
                # Calculate approximate width
                max_length = len(str(header))
                for row_data in data:
                    if isinstance(row_data, dict):
                        value = str(row_data.get(header, ""))
                        max_length = max(max_length, len(value))
                
                # Set width with padding
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[get_column_letter(col_idx)].width = adjusted_width

            # Ensure directory exists
            os.makedirs(os.path.dirname(self.file_path) if os.path.dirname(self.file_path) else '.', exist_ok=True)
            
            # Save workbook
            workbook.save(self.file_path)
            
            logger.info(f"Successfully wrote {len(data)} rows to Excel sheet '{sheet_name}'")
            return True
            
        except Exception as e:
            logger.error(f"Error writing Excel sheet to {self.file_path}: {e}")
            return False

# Helper function for backward compatibility and simple usage
def create_excel_template(file_path: str) -> bool:
    """
    Create an Excel template file for inventory data import.

    Args:
        file_path: Path where to create the template

    Returns:
        bool: True if template created successfully
    """
    if not EXCEL_AVAILABLE:
        logger.error("Cannot create Excel template: openpyxl not installed")
        return False

    try:
        # Create workbook and worksheet
        workbook = openpyxl.Workbook()
        worksheet = workbook.active
        worksheet.title = "Inventory_Template"

        # Define template headers
        headers = [
            'Item ID', 'Description', 'Category', 'Unit Cost ($)', 
            'Lead Time (Days)', 'Demand Rate (Units/Day)', 
            'Holding Cost Rate (%)', 'Current Stock', 'Reorder Point',
            'EOQ', 'Safety Stock', 'Supplier', 'Location'
        ]

        # Write header row
        for col_idx, header in enumerate(headers, 1):
            cell = worksheet.cell(row=1, column=col_idx, value=header)
            from openpyxl.styles import Font, PatternFill
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")

        # Add sample data row
        sample_data = [
            "ITEM-001", "Sample Product A", "Electronics", 25.50, 7, 10.0, 25.0, 100, 50, 40, 15, "Supplier ABC", "Warehouse A"
        ]
        
        for col_idx, value in enumerate(sample_data, 1):
            worksheet.cell(row=2, column=col_idx, value=value)

        # Adjust column widths
        for col_idx in range(1, len(headers) + 1):
            worksheet.column_dimensions[get_column_letter(col_idx)].width = 15

        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path) if os.path.dirname(file_path) else '.', exist_ok=True)
        
        # Save workbook
        workbook.save(file_path)
        
        logger.info(f"Excel template created at {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error creating Excel template: {e}")
        return False

# Helper function to get column letter (if not available from openpyxl.utils)
def get_column_letter(idx):
    """Get Excel column letter for column index (1-based)."""
    if EXCEL_AVAILABLE:
        from openpyxl.utils import get_column_letter
        return get_column_letter(idx)
    else:
        # Fallback implementation
        result = ""
        while idx > 0:
            idx, remainder = divmod(idx - 1, 26)
            result = chr(65 + remainder) + result
        return result
