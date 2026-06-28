# Inventory Optimization System CLI Reference

## Overview

The Inventory Optimization System Command Line Interface (CLI) provides a powerful way to interact with the system directly from the terminal. This reference document covers all available commands, options, and usage examples.

## Installation

The CLI is installed as part of the Inventory Optimization System package. To use it, simply run:

```bash
iop --help
```

Where `iop` is the command-line executable for the Inventory Optimization System.

## Global Options

The following options are available for all commands:

```
-v, --verbose    Enable verbose logging output
--help           Show help message and exit
```

## Commands

### validate

Validate inventory data before processing.

**Usage:**
```bash
iop validate [OPTIONS]
```

**Options:**
```
--data TEXT          JSON data as string
--data-file FILE     Path to JSON data file
```

**Examples:**
```bash
# Validate data from JSON string
iop validate --data '{"items": [{"item_id": "ITEM001", "quantity": 100}]}'

# Validate data from file
iop validate --data-file inventory.json

# Validate with verbose output
iop validate --data-file inventory.json --verbose
```

### forecast

Generate demand forecast for inventory items.

**Usage:**
```bash
iop forecast [OPTIONS]
```

**Options:**
```
--data TEXT          JSON data as string
--data-file FILE     Path to JSON data file
```

**Examples:**
```bash
# Generate forecast from JSON string
iop forecast --data '{"historical_data": [{"date": "2026-01-01", "demand": 45}]}'

# Generate forecast from file
iop forecast --data-file demand_history.json

# Forecast with verbose logging
iop forecast --data-file demand.json --verbose
```

### optimize

Run inventory optimization algorithms.

**Usage:**
```bash
iop optimize [OPTIONS]
```

**Options:**
```
--data TEXT          JSON data as string
--data-file FILE     Path to JSON data file
```

**Examples:**
```bash
# Run optimization from JSON string
iop optimize --data '{"inventory_items": [{"item_id": "ITEM001", "demand_rate": 10}]}'

# Run optimization from file
iop optimize --data-file inventory_data.json

# Optimization with verbose output
iop optimize --data-file data.json --verbose
```

### execute

Process execution recommendations to generate actionable orders.

**Usage:**
```bash
iop execute [OPTIONS]
```

**Options:**
```
--data TEXT          JSON data as string
--data-file FILE     Path to JSON data file
```

**Examples:**
```bash
# Process execution from JSON string
iop execute --data '{"optimization_results": [{"item_id": "ITEM001", "quantity": 100}]}'

# Process execution from file
iop execute --data-file execution_input.json

# Execution with verbose logging
iop execute --data-file input.json --verbose
```

### monitor

Process monitoring data to generate insights, exceptions, and recommendations.

**Usage:**
```bash
iop monitor [OPTIONS]
```

**Options:**
```
--execution-file FILE  Path to execution results JSON file
--optimization-file FILE  Path to optimization results JSON file
--classification-file FILE  Path to classification results JSON file
--forecast-file FILE      Path to forecast results JSON file
--output-file FILE       Path to output results JSON file
```

**Examples:**
```bash
# Process monitoring data from files
iop monitor \
  --execution-file exec_results.json \
  --optimization-file opt_results.json \
  --classification-file class_results.json \
  --forecast-file forecast_results.json

# Save monitoring results to file
iop monitor \
  --execution-file exec.json \
  --optimization-file opt.json \
  --output-file monitoring_results.json

# Monitor with verbose output
iop monitor --execution-file exec.json --verbose
```

### dashboard

Generate dashboard-ready data for visualization.

**Usage:**
```bash
iop dashboard [OPTIONS]
```

**Options:**
```
--output-file FILE  Path to output dashboard JSON file
```

**Examples:**
```bash
# Generate dashboard data and display in terminal
iop dashboard

# Generate dashboard data and save to file
iop dashboard --output-file dashboard_data.json

# Dashboard with verbose logging
iop dashboard --verbose
```

### status

Get current system status and health information.

**Usage:**
```bash
iop status [OPTIONS]
```

**Options:**
```
--output-file FILE  Path to output status JSON file
```

**Examples:**
```bash
# Display system status in terminal
iop status

# Save system status to file
iop status --output-file system_status.json

# Status with verbose output
iop status --verbose
```

## Exit Codes

The CLI returns the following exit codes:

- `0` - Success
- `1` - General error
- `2` - Invalid command or arguments
- `3` - Validation error
- `4` - File not found or access denied
- `5` - Processing error

## Environment Variables

The following environment variables can be used to configure the CLI:

```
IOP_LOG_LEVEL    Set logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
IOP_OUTPUT_FORMAT Set output format (json, table, yaml)
IOP_TIMEOUT      Set request timeout in seconds (default: 30)
```

## Examples

### Complete Inventory Optimization Workflow

```bash
# Step 1: Validate inventory data
iop validate --data-file inventory_input.json --verbose

# Step 2: Generate demand forecast
iop forecast --data-file demand_history.json --verbose

# Step 3: Run optimization based on forecast
iop optimize --data-file optimized_inputs.json --verbose

# Step 4: Process execution recommendations
iop execute --data-file execution_input.json --verbose

# Step 5: Process monitoring to generate insights
iop monitor \
  --execution-file execution_results.json \
  --optimization-file optimization_results.json \
  --verbose

# Step 6: Generate dashboard for reporting
iop dashboard --output-file daily_dashboard.json --verbose

# Step 7: Check system status
iop status --verbose
```

### Batch Processing

```bash
# Process multiple inventory files
for file in /data/inventory/*.json; do
  echo "Processing $file"
  iop validate --data-file "$file" --output-file "validated_$(basename "$file")"
done

# Generate forecasts for multiple product lines
for category in electronics clothing home; do
  iop forecast --data-file "${category}_demand.json" --output-file "${category}_forecast.json"
done
```

## Integration with Other Tools

### Using with cron for automated processing
```bash
# Daily inventory optimization at 2 AM
0 2 * * * /usr/local/bin/iop optimize --data-file /data/daily_inventory.json --output-file /data/optimization_results.json >> /var/log/iop_optimization.log 2>&1

# Forecast generation every 6 hours
0 */6 * * * /usr/local/bin/iop forecast --data-file /data/recent_demand.json --output-file /data/forecast.json >> /var/log/iop_forecast.log 2>&1
```

### Using in shell scripts
```bash
#!/bin/bash
# Inventory optimization workflow script

set -e  # Exit on any error

LOG_FILE="/var/log/iop_workflow_$(date +%Y%m%d_%H%M%S).log"
echo "Starting IOP workflow at $(date)" | tee -a "$LOG_FILE"

# Validate inventory data
echo "Step 1: Validating inventory data..." | tee -a "$LOG_FILE"
if ! iop validate --data-file /data/inventory_today.json >> "$LOG_FILE" 2>&1; then
  echo "ERROR: Inventory validation failed" | tee -a "$LOG_FILE"
  exit 1
fi

# Generate forecast
echo "Step 2: Generating demand forecast..." | tee -a "$LOG_FILE"
if ! iop forecast --data-file /data/demand_history.json >> "$LOG_FILE" 2>&1; then
  echo "ERROR: Forecast generation failed" | tee -a "$LOG_FILE"
  exit 1
fi

# Continue with optimization, execution, monitoring...
echo "Workflow completed successfully at $(date)" | tee -a "$LOG_FILE"
```

## Configuration

The CLI can be configured through a configuration file located at:
- `$HOME/.iop/config.yaml`
- `/etc/iopsystem/config.yaml`
- `./iop.config.yaml` (relative to current directory)

Configuration file format (YAML):
```yaml
log_level: "INFO"
output_format: "json"
timeout: 30
default_output_dir: "./output"
```

## Troubleshooting

### Common Issues

1. **Command not found**
   - Ensure the Inventory Optimization System is properly installed
   - Check that the installation directory is in your PATH
   - Try using the full path to the iop executable

2. **Permission denied**
   - Ensure you have read access to input files
   - Ensure you have write access to output files and directories
   - Check file and directory permissions

3. **Invalid JSON data**
   - Validate your JSON files with a JSON validator
   - Ensure proper escaping of special characters
   - Check for trailing commas in JSON (not valid in standard JSON)

4. **Memory issues with large files**
   - Consider splitting large input files into smaller batches
   - Use streaming processing capabilities if available
   - Increase system memory or use swap space

5. **Connection timeouts**
   - Check network connectivity to external systems
   - Verify API endpoints are accessible and responsive
   - Adjust timeout using IOP_TIMEOUT environment variable

## Getting Help

For additional help and support:
- Run `iop --help` for general help
- Run `iop <command> --help` for command-specific help
- Visit the documentation: https://docs.inventorysystem.example.com/cli
- Contact support: cli-support@inventorysystem.example.com
- Check the troubleshooting guide: https://docs.inventorysystem.example.com/troubleshooting

---
*Last updated: 2026-06-21*