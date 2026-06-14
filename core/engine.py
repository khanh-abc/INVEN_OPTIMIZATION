"""
Main processing engine for the inventory optimization system.
Implements the core validation-processing loop from the framework.
"""
import time
import logging
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from .exceptions import (
    InventoryOptimizationError, ValidationError,
    BranchExecutionError, DataNotFoundError
)
from .config import ConfigurationLoader


class ProcessingStatus(Enum):
    """Status of the processing engine."""
    INITIALIZED = "initialized"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class ProcessingResult:
    """Result from processing an inventory item through the system."""
    item_id: str
    success: bool
    branch_results: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    processing_time: float = 0.0
    timestamp: float = field(default_factory=time.time)


@dataclass
class EngineConfig:
    """Configuration for the processing engine."""
    max_iterations: int = 1000
    timeout_seconds: int = 300
    continue_on_error: bool = True
    validation_enabled: bool = True
    output_results: bool = True


class InventoryProcessingEngine:
    """
    Main processing engine that implements the WHILE loop from the framework:
    WHILE True:
        Read inventory data
        IF NOT validate_inventory_data(data):
            handle_invalid_data(data)
            BREAK or continue

        # Process through inventory optimization tree
        ... process through branches ...

        Store optimized parameters
        IF NOT more_inventory_items_to_process():
            output_optimization_results()
            BREAK
    """

    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize the inventory processing engine.

        Args:
            config_dir: Directory containing configuration files
        """
        self.config_loader = ConfigurationLoader(config_dir)
        self.system_config = self.config_loader.get_system_config()
        self.engine_config = EngineConfig(
            max_iterations=self.system_config.get('processing_loop', {}).get('max_iterations', 1000),
            timeout_seconds=self.system_config.get('processing_loop', {}).get('timeout_seconds', 300),
            continue_on_error=self.system_config.get('processing_loop', {}).get('continue_on_error', True)
        )

        # Set up logging
        self.logger = logging.getLogger(__name__)
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(getattr(logging,
                                       self.system_config.get('logging', {}).get('level', 'INFO')))

        # Processing state
        self.status = ProcessingStatus.INITIALIZED
        self.current_iteration = 0
        self.start_time: Optional[float] = None
        self.results: List[ProcessingResult] = []
        self.data_source: Optional[Callable[[], List[Dict[str, Any]]]] = None
        self.branches: Dict[str, Any] = {}  # Will hold initialized branch processors

        # Callbacks for extensibility
        self.on_item_processed: Optional[Callable[[ProcessingResult], None]] = None
        self.on_batch_complete: Optional[Callable[[List[ProcessingResult]], None]] = None
        self.on_error: Optional[Callable[[Exception, Dict[str, Any]], None]] = None

    def set_data_source(self, data_source_callable: Callable[[], List[Dict[str, Any]]]) -> None:
        """
        Set the data source function that provides inventory data.

        Args:
            data_source_callable: Function that returns a list of inventory data dictionaries
        """
        self.data_source = data_source_callable
        self.logger.info("Data source configured")

    def register_branch(self, name: str, branch_processor: Any) -> None:
        """
        Register a branch processor with the engine.

        Args:
            name: Name of the branch (should match configuration)
            branch_processor: Initialized branch processor instance
        """
        self.branches[name] = branch_processor
        self.logger.info(f"Branch '{name}' registered")

    def set_callbacks(self,
                     on_item_processed: Optional[Callable[[ProcessingResult], None]] = None,
                     on_batch_complete: Optional[Callable[[List[ProcessingResult]], None]] = None,
                     on_error: Optional[Callable[[Exception, Dict[str, Any]], None]] = None) -> None:
        """
        Set callback functions for processing events.

        Args:
            on_item_processed: Called after each item is processed
            on_batch_complete: Called after all items in a batch are processed
            on_error: Called when an error occurs during processing
        """
        self.on_item_processed = on_item_processed
        self.on_batch_complete = on_batch_complete
        self.on_error = on_error

    def _validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate inventory data. This is the decision point from the framework:
        Decision: Is data valid?

        Args:
            data: Inventory data dictionary to validate

        Returns:
            True if data is valid, False otherwise
        """
        if not self.engine_config.validation_enabled:
            return True

        # Basic validation - can be extended by specific validators in branches
        required_fields = ['item_id']  # At minimum, we need an item ID

        for field in required_fields:
            if field not in data or data[field] is None:
                self.logger.warning(f"Validation failed: missing required field '{field}'")
                return False

        # Additional validations can be added here
        # For example, check that numeric fields are actually numeric
        numeric_fields = ['annual_demand', 'unit_cost', 'ordering_cost', 'lead_time']
        for field in numeric_fields:
            if field in data and data[field] is not None:
                try:
                    float(data[field])
                except (ValueError, TypeError):
                    self.logger.warning(f"Validation failed: field '{field}' is not numeric")
                    return False

        return True

    def _handle_invalid_data(self, data: Dict[str, Any]) -> None:
        """
        Handle invalid data. This corresponds to the "Handle invalid data" process in the framework.

        Args:
            data: Invalid inventory data dictionary
        """
        item_id = data.get('item_id', 'UNKNOWN')
        self.logger.warning(f"Handling invalid data for item {item_id}: {data}")

        # In a real system, this might:
        # 1. Log the invalid data for later review
        # 2. Attempt to correct common errors
        # 3. Route to a data correction workflow
        # 4. Skip the item and continue processing

        # For now, we'll just log it and continue if continue_on_error is True
        if not self.engine_config.continue_on_error:
            raise ValidationError(f"Invalid data encountered and continue_on_error is False: {data}")

    def _more_items_to_process(self, data_batch: List[Dict[str, Any]],
                              current_index: int) -> bool:
        """
        Determine if there are more items to process.
        This is the decision point: "More data to process?"

        Args:
            data_batch: The complete batch of data
            current_index: Current index in the batch

        Returns:
            True if there are more items to process, False otherwise
        """
        return current_index < len(data_batch) - 1

    def _output_results(self, results: List[ProcessingResult]) -> None:
        """
        Output the optimization results.
        This corresponds to the "Output results" step in the framework.

        Args:
            results: List of processing results to output
        """
        if not self.engine_config.output_results:
            return

        self.logger.info(f"Outputting results for {len(results)} processed items")

        # In a real system, this might:
        # 1. Save results to a database
        # 2. Generate reports
        # 3. Send results to downstream systems (ERP, WMS, etc.)
        # 4. Display results to the user

        # For now, we'll log a summary
        successful = sum(1 for r in results if r.success)
        failed = len(results) - successful

        self.logger.info(f"Results Summary: {successful} successful, {failed} failed")

        # Log details of failed items if any
        if failed > 0:
            failed_items = [r for r in results if not r.success]
            for result in failed_items[:5]:  # Show first 5 failures
                self.logger.warning(f"Failed item {result.item_id}: {result.error_message}")
            if len(failed_items) > 5:
                self.logger.warning(f"... and {len(failed_items) - 5} more failures")

    def process_batch(self, data_batch: Optional[List[Dict[str, Any]]] = None) -> List[ProcessingResult]:
        """
        Process a batch of inventory data through the system.
        Implements the main WHILE loop from the framework.

        Args:
            data_batch: Optional batch of data to process. If None, uses the configured data source.

        Returns:
            List of processing results
        """
        if self.status == ProcessingStatus.RUNNING:
            raise InventoryOptimizationError("Engine is already running")

        self.status = ProcessingStatus.RUNNING
        self.start_time = time.time()
        self.current_iteration = 0
        batch_results: List[ProcessingResult] = []

        try:
            # Get data to process
            if data_batch is None:
                if self.data_source is None:
                    raise DataNotFoundError("No data source configured")
                data_batch = self.data_source()

            if not data_batch:
                self.logger.warning("No data to process")
                return batch_results

            self.logger.info(f"Starting processing of {len(data_batch)} inventory items")

            # Main processing loop - this is the WHILE True loop from the framework
            for index, data_item in enumerate(data_batch):
                self.current_iteration = index

                # Check for timeout
                if self.start_time and (time.time() - self.start_time) > self.engine_config.timeout_seconds:
                    self.logger.warning(f"Processing timeout reached after {self.engine_config.timeout_seconds} seconds")
                    break

                # Check for max iterations
                if index >= self.engine_config.max_iterations:
                    self.logger.warning(f"Maximum iterations ({self.engine_config.max_iterations}) reached")
                    break

                # Process single item
                item_result = self._process_single_item(data_item)
                batch_results.append(item_result)

                # Call item-level callback if set
                if self.on_item_processed:
                    try:
                        self.on_item_processed(item_result)
                    except Exception as e:
                        self.logger.error(f"Error in on_item_processed callback: {e}")
                        if self.on_error:
                            self.on_error(e, {'item_id': data_item.get('item_id', 'UNKNOWN')})

                # Check if we should continue processing more items
                if not self._more_items_to_process(data_batch, index):
                    break

            # Store results
            self.results.extend(batch_results)

            # Output results (the "Output results" step in framework)
            self._output_results(batch_results)

            # Call batch completion callback if set
            if self.on_batch_complete:
                try:
                    self.on_batch_complete(batch_results)
                except Exception as e:
                    self.logger.error(f"Error in on_batch_complete callback: {e}")
                    if self.on_error:
                        self.on_error(e, {'batch_size': len(batch_results)})

            self.status = ProcessingStatus.COMPLETED
            self.logger.info(f"Processing completed successfully in {time.time() - self.start_time:.2f} seconds")

        except Exception as e:
            self.status = ProcessingStatus.ERROR
            self.logger.error(f"Error during processing: {e}", exc_info=True)
            if self.on_error:
                try:
                    self.on_error(e, {'batch_size': len(data_batch) if data_batch else 0})
                except Exception as callback_error:
                    self.logger.error(f"Error in error callback: {callback_error}")
            raise

        finally:
            # Ensure we reset to a known state on completion or error
            if self.status == ProcessingStatus.RUNNING:
                self.status = ProcessingStatus.COMPLETED

        return batch_results

    def _process_single_item(self, data: Dict[str, Any]) -> ProcessingResult:
        """
        Process a single inventory item through all branches.
        This implements the core processing through the inventory optimization tree.

        Args:
            data: Inventory data dictionary for a single item

        Returns:
            ProcessingResult for the item
        """
        start_time = time.time()
        item_id = data.get('item_id', f'UNKNOWN_{int(time.time())}')
        branch_results: Dict[str, Any] = {}

        try:
            self.logger.debug(f"Processing item {item_id}")

            # Step 1: Read input data (already done by caller)
            # Step 2: Validation Check - Decision: Is data valid?
            if not self._validate_data(data):
                self._handle_invalid_data(data)
                return ProcessingResult(
                    item_id=item_id,
                    success=False,
                    error_message="Data validation failed",
                    processing_time=time.time() - start_time
                )

            # Step 3: Process through inventory optimization tree
            # Execute branches in order of priority
            sorted_branches = sorted(
                [(name, branch) for name, branch in self.branches.items()],
                key=lambda x: self.system_config.get('branches', {}).get(x[0], {}).get('priority', 999)
            )

            for branch_name, branch_processor in sorted_branches:
                branch_config = self.config_loader.get_branch_config(branch_name)
                if not branch_config.get('enabled', True):
                    self.logger.debug(f"Skipping disabled branch: {branch_name}")
                    continue

                try:
                    self.logger.debug(f"Executing branch: {branch_name}")
                    branch_result = branch_processor.process(data, branch_results)
                    branch_results[branch_name] = branch_result
                    self.logger.debug(f"Branch {branch_name} completed successfully")
                except Exception as e:
                    self.logger.error(f"Error in branch '{branch_name}': {e}", exc_info=True)
                    if not self.engine_config.continue_on_error:
                        raise BranchExecutionError(f"Branch '{branch_name}' failed: {str(e)}")
                    branch_results[branch_name] = {
                        'error': str(e),
                        'success': False
                    }
                    # Continue with other branches if continue_on_error is True

            # Step 4: Store optimized parameters (handled by individual branches)
            # Step 5: The loop continuation is handled by the outer process_batch method

            processing_time = time.time() - start_time
            self.logger.debug(f"Item {item_id} processed successfully in {processing_time:.3f} seconds")

            return ProcessingResult(
                item_id=item_id,
                success=True,
                branch_results=branch_results,
                processing_time=processing_time
            )

        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Error processing item {item_id}: {e}", exc_info=True)
            return ProcessingResult(
                item_id=item_id,
                success=False,
                error_message=str(e),
                processing_time=processing_time,
                branch_results=branch_results
            )

    def get_status(self) -> Dict[str, Any]:
        """
        Get the current status of the processing engine.

        Returns:
            Dictionary containing status information
        """
        status_info = {
            'status': self.status.value,
            'current_iteration': self.current_iteration,
            'total_results': len(self.results),
            'branches_registered': list(self.branches.keys()),
            'engine_config': {
                'max_iterations': self.engine_config.max_iterations,
                'timeout_seconds': self.engine_config.timeout_seconds,
                'continue_on_error': self.engine_config.continue_on_error
            }
        }

        if self.start_time:
            status_info['elapsed_time'] = time.time() - self.start_time
            if self.status == ProcessingStatus.RUNNING:
                status_info['status'] = 'running'

        return status_info

    def reset(self) -> None:
        """Reset the engine to initial state."""
        self.status = ProcessingStatus.INITIALIZED
        self.current_iteration = 0
        self.start_time = None
        self.results.clear()
        self.logger.info("Engine reset to initial state")