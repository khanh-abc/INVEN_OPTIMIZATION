"""
Data Collection & Validation branch for the inventory optimization system.
Implements data sourcing, validation, quality checks, and signal processing.
"""
from .validator import InventoryDataValidator, validate_inventory_item, validate_inventory_batch
from .sources import (
    DataSourceHandler, CSVDataSource, JSONDataSource, APIDataSource,
    DatabaseDataSource, InMemoryDataSource,
    create_csv_source, create_json_source, create_api_source,
    create_database_source, create_in_memory_source,
    create_data_source_from_config
)
from .quality_checks import (
    DataQualityChecker, check_data_completeness, check_data_accuracy,
    check_data_consistency, check_data_timeliness,
    run_all_data_quality_checks, get_quality_score
)
from .signal_processing import (
    DemandSignalProcessor, process_demand_signal, segment_demand_xyz,
    isolate_promotional_effects
)

__all__ = [
    # Validator
    InventoryDataValidator,
    validate_inventory_item,
    validate_inventory_batch,

    # Sources
    DataSourceHandler,
    CSVDataSource,
    JSONDataSource,
    APIDataSource,
    DatabaseDataSource,
    InMemoryDataSource,
    create_csv_source,
    create_json_source,
    create_api_source,
    create_database_source,
    create_in_memory_source,
    create_data_source_from_config,

    # Quality Checks
    DataQualityChecker,
    check_data_completeness,
    check_data_accuracy,
    check_data_consistency,
    check_data_timeliness,
    run_all_data_quality_checks,
    get_quality_score,

    # Signal Processing
    DemandSignalProcessor,
    process_demand_signal,
    segment_demand_xyz,
    isolate_promotional_effects
]
