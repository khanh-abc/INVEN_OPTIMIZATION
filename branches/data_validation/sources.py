"""
Data source handlers for the inventory optimization system.
Handles various data sources as part of the Data Collection & Validation branch.
"""
import abc
import csv
import json
import logging
from typing import Dict, Any, List, Optional, Callable, Iterator, Union
from pathlib import Path
from core.exceptions import DataNotFoundError, InventoryOptimizationError


class DataSourceHandler(abc.ABC):
    """Abstract base class for data source handlers."""

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.INFO)

    @abc.abstractmethod
    def load_data(self) -> List[Dict[str, Any]]:
        """
        Load data from the source.

        Returns:
            List of dictionaries containing inventory data
        """
        pass

    @abc.abstractmethod
    def validate_connection(self) -> bool:
        """
        Validate that the data source is accessible and usable.

        Returns:
            True if the data source is valid, False otherwise
        """
        pass

    def get_item_count(self) -> int:
        """
        Get the number of items in the data source without loading all data.

        Returns:
            Number of items available
        """
        try:
            data = self.load_data()
            return len(data)
        except Exception:
            return 0


class CSVDataSource(DataSourceHandler):
    """Handles loading inventory data from CSV files."""

    def __init__(self, file_path: Union[str, Path], encoding: str = 'utf-8',
                 delimiter: str = ',', has_header: bool = True):
        """
        Initialize CSV data source.

        Args:
            file_path: Path to the CSV file
            encoding: File encoding (default: utf-8)
            delimiter: CSV delimiter (default: comma)
            has_header: Whether the CSV has a header row (default: True)
        """
        super().__init__()
        self.file_path = Path(file_path)
        self.encoding = encoding
        self.delimiter = delimiter
        self.has_header = has_header

        if not self.file_path.exists():
            raise DataNotFoundError(f"CSV file not found: {self.file_path}")

    def load_data(self) -> List[Dict[str, Any]]:
        """Load data from CSV file."""
        self.logger.info(f"Loading data from CSV: {self.file_path}")
        data = []

        try:
            with open(self.file_path, 'r', encoding=self.encoding) as csvfile:
                if self.has_header:
                    reader = csv.DictReader(csvfile, delimiter=self.delimiter)
                else:
                    # If no header, we need to know the column names
                    # For now, we'll assume a standard set or require column names to be provided
                    raise InventoryOptimizationError("CSV without header requires column names to be specified")

                for row_num, row in enumerate(reader, start=2 if self.has_header else 1):  # Start at 2 if header (accounting for header row)
                    try:
                        # Convert empty strings to None
                        cleaned_row = {k: (v if v != '' else None) for k, v in row.items()}
                        data.append(cleaned_row)
                    except Exception as e:
                        self.logger.warning(f"Error processing row {row_num}: {e}")
                        continue

            self.logger.info(f"Loaded {len(data)} records from CSV: {self.file_path}")
            return data

        except Exception as e:
            self.logger.error(f"Error loading CSV file {self.file_path}: {e}")
            raise DataNotFoundError(f"Failed to load CSV data: {str(e)}")

    def validate_connection(self) -> bool:
        """Validate that the CSV file is readable."""
        try:
            # Try to read just the first few lines
            with open(self.file_path, 'r', encoding=self.encoding) as csvfile:
                if self.has_header:
                    next(csvfile)  # Skip header
                # Try to read one data line
                next(csvfile, None)
            return True
        except Exception as e:
            self.logger.error(f"CSV validation failed: {e}")
            return False


class JSONDataSource(DataSourceHandler):
    """Handles loading inventory data from JSON files."""

    def __init__(self, file_path: Union[str, Path], encoding: str = 'utf-8'):
        """
        Initialize JSON data source.

        Args:
            file_path: Path to the JSON file
            encoding: File encoding (default: utf-8)
        """
        super().__init__()
        self.file_path = Path(file_path)
        self.encoding = encoding

        if not self.file_path.exists():
            raise DataNotFoundError(f"JSON file not found: {self.file_path}")

    def load_data(self) -> List[Dict[str, Any]]:
        """Load data from JSON file."""
        self.logger.info(f"Loading data from JSON: {self.file_path}")
        try:
            with open(self.file_path, 'r', encoding=self.encoding) as jsonfile:
                data = json.load(jsonfile)

            # Handle different JSON structures
            if isinstance(data, list):
                # Array of objects
                pass
            elif isinstance(data, dict):
                # Single object or object with arrays
                # Look for common inventory data keys
                if 'items' in data and isinstance(data['items'], list):
                    data = data['items']
                elif 'inventory' in data and isinstance(data['inventory'], list):
                    data = data['inventory']
                elif 'data' in data and isinstance(data['data'], list):
                    data = data['data']
                else:
                    # Treat as single item
                    data = [data]
            else:
                raise DataNotFoundError(f"Unexpected JSON structure in {self.file_path}")

            self.logger.info(f"Loaded {len(data)} records from JSON: {self.file_path}")
            return data

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in file {self.file_path}: {e}")
            raise DataNotFoundError(f"Invalid JSON file: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error loading JSON file {self.file_path}: {e}")
            raise DataNotFoundError(f"Failed to load JSON data: {str(e)}")

    def validate_connection(self) -> bool:
        """Validate that the JSON file is readable and valid."""
        try:
            with open(self.file_path, 'r', encoding=self.encoding) as jsonfile:
                json.load(jsonfile)
            return True
        except Exception as e:
            self.logger.error(f"JSON validation failed: {e}")
            return False


class APIDataSource(DataSourceHandler):
    """Handles loading inventory data from REST APIs."""

    def __init__(self, url: str, headers: Optional[Dict[str, str]] = None,
                 params: Optional[Dict[str, Any]] = None,
                 auth: Optional[Any] = None,
                 data_path: str = '$'):
        """
        Initialize API data source.

        Args:
            url: API endpoint URL
            headers: HTTP headers to include
            params: Query parameters
            auth: Authentication tuple or object
            data_path: JSON path to extract data array (simplified - just looks for common keys)
        """
        super().__init__()
        self.url = url
        self.headers = headers or {}
        self.params = params or {}
        self.auth = auth
        self.data_path = data_path
        self.logger.info(f"Initialized API data source for: {url}")

    def load_data(self) -> List[Dict[str, Any]]:
        """Load data from API endpoint."""
        try:
            import requests
        except ImportError:
            raise InventoryOptimizationError("Requests library required for API data source. Install with: pip install requests")

        self.logger.info(f"Loading data from API: {self.url}")
        try:
            response = requests.get(
                self.url,
                headers=self.headers,
                params=self.params,
                auth=self.auth,
                timeout=30
            )
            response.raise_for_status()

            data = response.json()

            # Extract data array from common response patterns
            if isinstance(data, list):
                # Direct array of items
                pass
            elif isinstance(data, dict):
                # Look for common keys that contain the data array
                possible_keys = ['items', 'inventory', 'data', 'results', 'records']
                found = False
                for key in possible_keys:
                    if key in data and isinstance(data[key], list):
                        data = data[key]
                        found = True
                        break
                if not found:
                    # Treat the whole dict as a single item
                    data = [data]
            else:
                # Single value - wrap in list
                data = [data]

            self.logger.info(f"Loaded {len(data)} records from API: {self.url}")
            return data

        except requests.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            raise DataNotFoundError(f"Failed to fetch data from API: {str(e)}")
        except ValueError as e:
            self.logger.error(f"Invalid JSON response from API: {e}")
            raise DataNotFoundError(f"Invalid JSON response from API: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error loading data from API {self.url}: {e}")
            raise DataNotFoundError(f"Failed to load API data: {str(e)}")

    def validate_connection(self) -> bool:
        """Validate that the API endpoint is accessible."""
        try:
            import requests
            response = requests.get(
                self.url,
                headers=self.headers,
                params=self.params,
                auth=self.auth,
                timeout=10
            )
            return response.status_code < 500  # Accept 4xx as potentially valid (client issues, not server)
        except Exception as e:
            self.logger.error(f"API validation failed: {e}")
            return False


class DatabaseDataSource(DataSourceHandler):
    """Handles loading inventory data from databases."""

    def __init__(self, connection_string: str, query: str,
                 engine_type: str = 'sqlite'):
        """
        Initialize database data source.

        Args:
            connection_string: Database connection string
            query: SQL query to execute
            engine_type: Type of database ('sqlite', 'postgresql', 'mysql', etc.)
        """
        super().__init__()
        self.connection_string = connection_string
        self.query = query
        self.engine_type = engine_type.lower()
        self.logger.info(f"Initialized {engine_type} database data source")

    def load_data(self) -> List[Dict[str, Any]]:
        """Load data from database."""
        try:
            import sqlalchemy
            from sqlalchemy import create_engine, text
        except ImportError:
            raise InventoryOptimizationError("SQLAlchemy required for database data source. Install with: pip install sqlalchemy")

        self.logger.info(f"Loading data from {self.engine_type} database")
        try:
            engine = create_engine(self.connection_string)
            with engine.connect() as connection:
                result = connection.execute(text(self.query))
                # Convert to list of dictionaries
                data = [dict(row) for row in result.fetchall()]

            self.logger.info(f"Loaded {len(data)} records from database")
            return data

        except Exception as e:
            self.logger.error(f"Error loading data from database: {e}")
            raise DataNotFoundError(f"Failed to load database data: {str(e)}")

    def validate_connection(self) -> bool:
        """Validate that the database connection works."""
        try:
            import sqlalchemy
            from sqlalchemy import create_engine, text
            engine = create_engine(self.connection_string)
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return True
        except Exception as e:
            self.logger.error(f"Database validation failed: {e}")
            return False


class InMemoryDataSource(DataSourceHandler):
    """Handles inventory data that's already in memory."""

    def __init__(self, data: List[Dict[str, Any]]):
        """
        Initialize in-memory data source.

        Args:
            data: List of inventory data dictionaries
        """
        super().__init__()
        self._data = data
        self.logger.info(f"Initialized in-memory data source with {len(data)} items")

    def load_data(self) -> List[Dict[str, Any]]:
        """Return the in-memory data."""
        return self._data.copy()  # Return a copy to prevent accidental modification

    def validate_connection(self) -> bool:
        """Validate that the in-memory data is accessible."""
        return isinstance(self._data, list) and all(isinstance(item, dict) for item in self._data)


# Factory functions for creating data sources
def create_csv_source(file_path: Union[str, Path], **kwargs) -> CSVDataSource:
    """Create a CSV data source."""
    return CSVDataSource(file_path, **kwargs)


def create_json_source(file_path: Union[str, Path], **kwargs) -> JSONDataSource:
    """Create a JSON data source."""
    return JSONDataSource(file_path, **kwargs)


def create_api_source(url: str, **kwargs) -> APIDataSource:
    """Create an API data source."""
    return APIDataSource(url, **kwargs)


def create_database_source(connection_string: str, query: str, **kwargs) -> DatabaseDataSource:
    """Create a database data source."""
    return DatabaseDataSource(connection_string, query, **kwargs)


def create_in_memory_source(data: List[Dict[str, Any]]) -> InMemoryDataSource:
    """Create an in-memory data source."""
    return InMemoryDataSource(data)


# Utility function to create a data source from configuration
def create_data_source_from_config(config: Dict[str, Any]) -> DataSourceHandler:
    """
    Create a data source from configuration dictionary.

    Expected config format:
    {
        'type': 'csv|json|api|database|memory',
        'file_path': 'path/to/file.csv',  # for csv, json
        'url': 'http://api.example.com/data',  # for api
        'connection_string': 'sqlite:///database.db',  # for database
        'query': 'SELECT * FROM inventory',  # for database
        'data': [...],  # for memory
        // other type-specific parameters...
    }
    """
    source_type = config.get('type', '').lower()

    if source_type == 'csv':
        file_path = config.get('file_path')
        if not file_path:
            raise ValueError("file_path required for CSV data source")
        return create_csv_source(file_path, **{k: v for k, v in config.items() if k not in ['type', 'file_path']})

    elif source_type == 'json':
        file_path = config.get('file_path')
        if not file_path:
            raise ValueError("file_path required for JSON data source")
        return create_json_source(file_path, **{k: v for k, v in config.items() if k not in ['type', 'file_path']})

    elif source_type == 'api':
        url = config.get('url')
        if not url:
            raise ValueError("url required for API data source")
        return create_api_source(url, **{k: v for k, v in config.items() if k not in ['type', 'url']})

    elif source_type == 'database':
        connection_string = config.get('connection_string')
        query = config.get('query')
        if not connection_string:
            raise ValueError("connection_string required for database data source")
        if not query:
            raise ValueError("query required for database data source")
        return create_database_source(connection_string, query, **{k: v for k, v in config.items() if k not in ['type', 'connection_string', 'query']})

    elif source_type == 'memory':
        data = config.get('data')
        if data is None:
            raise ValueError("data required for in-memory data source")
        return create_in_memory_source(data)

    else:
        raise ValueError(f"Unsupported data source type: {source_type}")


if __name__ == "__main__":
    # Example usage
    import tempfile
    import os

    # Create a sample CSV file for testing
    sample_data = [
        {'item_id': 'ITEM001', 'description': 'Test Item 1', 'annual_demand': '1000', 'unit_cost': '10.5', 'ordering_cost': '25', 'holding_cost_rate': '0.2', 'lead_time': '5'},
        {'item_id': 'ITEM002', 'description': 'Test Item 2', 'annual_demand': '500', 'unit_cost': '20.0', 'ordering_cost': '30', 'holding_cost_rate': '0.15', 'lead_time': '7'},
    ]

    with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
        writer = csv.DictWriter(f, fieldnames=['item_id', 'description', 'annual_demand', 'unit_cost', 'ordering_cost', 'holding_cost_rate', 'lead_time'])
        writer.writeheader()
        writer.writerows(sample_data)
        temp_file = f.name

    try:
        # Test CSV data source
        csv_source = create_csv_source(temp_file)
        print(f"CSV source validation: {csv_source.validate_connection()}")
        data = csv_source.load_data()
        print(f"Loaded {len(data)} records from CSV")
        for item in data:
            print(f"  {item}")

        # Test in-memory data source
        mem_source = create_in_memory_source(sample_data)
        print(f"\nIn-memory source validation: {mem_source.validate_connection()}")
        mem_data = mem_source.load_data()
        print(f"Loaded {len(mem_data)} records from memory")

    finally:
        # Clean up
        os.unlink(temp_file)