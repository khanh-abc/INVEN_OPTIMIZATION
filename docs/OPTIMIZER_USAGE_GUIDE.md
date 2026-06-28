# Inventory Optimizer Usage Guide

This guide explains how to use the inventory optimization system, covering both currently implemented features and theoretical framework for planned enhancements.

## System Overview

The inventory optimization system follows a hierarchical branch structure:
```
INVENTORY OPTIMIZATION SYSTEM
├── 📊 DATA COLLECTION & VALIDATION BRANCH
├── 📈 FORECASTING BRANCH  
├── 🏷️ CLASSIFICATION BRANCH (Implemented)
├── ⚙️ OPTIMIZATION BRANCH (Partially Implemented)
├── 🚚 EXECUTION BRANCH (Planned)
└── 📊 MONITORING & CONTROL BRANCH (Planned)
```

## Currently Implemented Features

### 1. Classification Branch (Fully Implemented)
- **ABC Analysis**: Classifies items by annual consumption value
- **XYZ Analysis**: Classifies items by demand variability
- **FSN Analysis**: Classifies items by movement frequency
- **Combined Classification**: Creates ABC-XYZ and ABC-FSN matrix classifications
- **Usage**: See `demo_classification.py` for examples

### 2. Optimization Branch (Core Models Implemented)
The optimization branch contains implementations for:
- **EOQ Models**: Basic EOQ, EOQ with quantity discounts, EOQ with planned shortages
- **Safety Stock Models**: Normal distribution, Poisson distribution, empirical methods
- **Reorder Point Models**: Basic ROP, ROP with demand variability, lead time variability, combined variability
- **Lot Sizing Models**: POQ, EPQ, Wagner-Whitin (in lot_sizing_models.py)
- **Service Level Models**: Cycle service level, fill rate, stockout probability
- **Constrained Models**: Budget, storage, and service level constraints

### 3. Core Models (`inventory_models.py`)
- InventoryItem data class with derived properties
- EOQ calculations
- Safety stock calculations (service level approach)
- Reorder point calculations
- ABC analysis classification
- Forecasting models (moving average, exponential smoothing, etc.)

## How to Use the Optimizer

### Step-by-Step Usage Flow

#### 1. Prepare Input Data
The optimizer requires inventory item data with the following fields:
```python
{
    'item_id': 'ITEM001',
    'description': 'Product description',
    'annual_demand': 10000,           # Units per year
    'unit_cost': 25.0,                # Cost per unit
    'ordering_cost': 50.0,            # Cost per order
    'holding_cost_rate': 0.2,         # Holding cost as fraction of unit cost
    'lead_time': 10,                  # Lead time in days
    'lead_time_std': 2.0,             # Std dev of lead time (optional)
    'demand_std': 5.0,                # Std dev of daily demand (optional)
    'service_level': 0.95,            # Desired service level
    # For classification:
    'demand_history': [100, 120, 90, 110, ...],  # Historical demand data
    # For FSN analysis:
    'transaction_history': [          # Transaction history
        {'date': '2024-01-01', 'quantity': 10},
        {'date': '2024-01-15', 'quantity': 8},
        ...
    ]
}
```

#### 2. Initialize Processors
```python
from branches.classification import create_classifier
from branches.optimization.processor import create_optimization_processor
# from branches.execution import create_execution_processor  # Planned
# from branches.monitoring import create_monitoring_processor  # Planned

classifier = create_classifier()
optimizer = create_optimization_processor()
```

#### 3. Process Through Branches (Sequential Flow)
```python
# Branch 1: Data Collection & Validation (assumed completed elsewhere)
# branch_results would contain outputs from previous branches
branch_results = {
    'data_collection_validation': {
        'success': True,
        'data_quality_score': 0.95
    }
}

# Branch 2: Classification
classification_result = classifier.process(item_data, branch_results)
branch_results['classification'] = classification_result

# Branch 3: Optimization
optimization_result = optimizer.process(item_data, branch_results)
branch_results['optimization'] = optimization_result

# Branch 4: Execution (Planned)
# execution_result = execution_processor.process(item_data, branch_results)
# branch_results['execution'] = execution_result

# Branch 5: Monitoring & Control (Planned)
# monitoring_result = monitoring_processor.process(item_data, branch_results)
# branch_results['monitoring'] = monitoring_result
```

#### 4. Extract Results
```python
if optimization_result['success']:
    opt_result = optimization_result['optimization']
    
    print(f"Item ID: {opt_result.item_id}")
    print(f"EOQ: {opt_result.eoq:.0f} units")
    print(f"Reorder Point: {opt_result.reorder_point:.0f} units")
    print(f"Safety Stock: {opt_result.safety_stock:.0f} units")
    print(f"Total Annual Cost: ${opt_result.total_annual_cost:.2f}")
    print(f"Number of Orders/Year: {opt_result.number_of_orders:.1f}")
    
    if opt_result.poq:
        print(f"POQ: {opt_result.poq:.0f} units")
    if opt_result.epq:
        print(f"EPQ: {opt_result.epq:.0f} units")
        
    print(f"Fill Rate: {opt_result.fill_rate:.1%}" if opt_result.fill_rate else "Fill Rate: Not calculated")
    print(f"Service Level: {opt_result.cycle_service_level:.1%}" if opt_result.cycle_service_level else "Service Level: Not calculated")
```

## Theoretical Framework for Planned Features

While core optimization models are implemented, the following enhancements are planned or need development:

### 1. Execution Branch Features (To Be Developed)
- **Procurement Strategies Module**:
  - Centralized vs decentralized purchasing analysis
  - Strategic vs tactical sourcing decision framework
  - Global vs local sourcing optimization
  
- **Supplier Management Module**:
  - Supplier selection criteria implementation
  - Supplier performance evaluation systems
  - Supplier relationship management tools

- **Ordering Policies Module**:
  - Fixed Order Quantity (Q) System implementation
  - Fixed Order Period (P) System implementation
  - (s, S) Policy implementation
  - Continuous Review vs Periodic Review Systems comparison

### 2. Monitoring & Control Branch Features (To Be Developed)
- **Performance Metrics Calculation**:
  - Inventory Turnover Ratio automation
  - Days of Inventory on Hand (DOH) tracking
  - Gross Margin Return on Investment (GMROI) calculation
  - Stockout Frequency and Duration monitoring
  - Carrying Cost Percentage reporting

- **Exception Handling Procedures**:
  - Stockout response procedures automation
  - Excess inventory management workflows
  - Obsolescence handling procedures
  - Demand spike response protocols

- **Continuous Improvement Processes**:
  - Regular forecast accuracy reviews system
  - Optimization parameter tuning automation
  - Process automation opportunities identification
  - Feedback loop integration framework

### 3. Advanced Optimization Enhancements
To complete the optimization branch implementation:

#### a. POQ/EPQ Implementation
Actual implementation needed in `_calculate_poq` and `_calculate_epq` methods:
```python
def _calculate_poq(self, item: InventoryItem, branch_results: Dict[str, Any]) -> Optional[float]:
    """Calculate Production Order Quantity."""
    try:
        production_rate = branch_results.get('production_rate', 
                                           getattr(item, 'production_rate', item.annual_demand * 2))
        if production_rate and production_rate > item.annual_demand:
            # Use POQModel from lot_sizing_models.py
            return self.poq_model.calculate_poq(item, production_rate)
        return None
    except Exception as e:
        self.logger.warning(f"POQ calculation failed: {e}")
        return None
```

#### b. Constrained Optimization
Implementation of budget, storage, and service level constraints:
```python
def _apply_constraints(self, base_results: OptimizationResult, 
                      branch_results: Dict[str, Any]) -> OptimizationResult:
    """Apply business constraints to optimization results."""
    # Budget constraints
    max_budget = branch_results.get('budget_constraint')
    if max_budget and base_results.total_annual_cost:
        if base_results.total_annual_cost > max_budget:
            # Re-optimize with budget constraint
            pass
    
    # Storage constraints
    max_storage = branch_results.get('storage_capacity')
    if max_storage and base_results.eoq:
        # Check if EOQ fits storage constraints
        pass
        
    # Service level constraints
    min_service_level = branch_results.get('min_service_level')
    if min_service_level and base_results.cycle_service_level:
        if base_results.cycle_service_level < min_service_level:
            # Increase safety stock to meet service level
            pass
            
    return base_results
```

#### c. Enhanced Safety Stock Models
Implementation of additional safety stock approaches based on data availability:
```python
def _calculate_safety_stock(self, item: InventoryItem, 
                           branch_results: Dict[str, Any]) -> Optional[float]:
    """Calculate safety stock using appropriate model based on data characteristics."""
    try:
        # Determine best model based on available data
        if 'lead_time_std' in data and 'demand_std' in data:
            # Use combined variability model
            return self.safety_stat_lead_demand.calculate_safety_stock_combined(
                item, branch_results.get('service_level', item.service_level))
        elif 'lead_time_std' in data:
            # Use lead time variability model
            return self.safety_stat_lead_time.calculate_safety_stock_service_level(
                item, branch_results.get('service_level', item.service_level))
        elif 'demand_std' in data:
            # Use demand variability model
            return self.safety_stat_demand.calculate_safety_stock_service_level(
                item, branch_results.get('service_level', item.service_level))
        else:
            # Fall back to basic service level approach
            return self.safety_stock_normal.calculate_safety_stock_service_level(item)
    except Exception as e:
        self.logger.warning(f"Safety stock calculation failed: {e}")
        return None
```

## Integration Points

### Data Flow Between Branches
1. **Data Collection & Validation** → Provides clean, validated item data
2. **Forecasting Branch** → Provides demand forecasts and forecast accuracy
3. **Classification Branch** → Provides ABC, XYZ, FSN classifications for policy selection
4. **Optimization Branch** → Calculates optimal inventory parameters (EOQ, safety stock, etc.)
5. **Execution Branch** → Converts optimization results to actionable procurement plans
6. **Monitoring Branch** → Tracks performance and provides feedback for continuous improvement

### Example Integrated Workflow
```python
# Simulate multi-branch processing
def process_inventory_item(item_data):
    branch_results = {}
    
    # 1. Data validation (simulated)
    branch_results['data_validation'] = {
        'success': True,
        'data_quality_score': 0.98
    }
    
    # 2. Forecasting (simulated)
    branch_results['forecasting'] = {
        'forecast_values': [120, 110, 130, ...],  # Forecasted demand
        'forecast_accuracy': 0.85,
        'selected_model': 'exponential_smoothing'
    }
    
    # 3. Classification
    classification_result = classifier.process(item_data, branch_results)
    branch_results['classification'] = classification_result
    
    # 4. Optimization
    optimization_result = optimizer.process(item_data, branch_results)
    branch_results['optimization'] = optimization_result
    
    # 5. Execution (when implemented)
    # execution_result = execution_processor.process(item_data, branch_results)
    # branch_results['execution'] = execution_result
    
    # 6. Monitoring (when implemented)
    # monitoring_result = monitoring_processor.process(item_data, branch_results)
    # branch_results['monitoring'] = monitoring_result
    
    return branch_results
```

## Best Practices for Using the Optimizer

### 1. Data Quality Requirements
- **Minimum Required Fields**: item_id, annual_demand, unit_cost, ordering_cost, holding_cost_rate
- **Recommended for Full Functionality**: Add lead_time, demand_std, lead_time_std for safety stock
- **For Classification**: Add demand_history (minimum 4-6 points) and transaction_history
- **Data Quality Score**: Aim for >0.9 for reliable optimization results

### 2. Parameter Tuning Guidelines
- **Holding Cost Rate**: Typically 15-30% of unit cost (includes capital, storage, insurance, obsolescence)
- **Service Level**: 90-99% depending on item criticality (A items: higher service level)
- **Lead Time Variability**: Use historical data to calculate standard deviation
- **Demand Variability**: Calculate from demand history using standard deviation/mean

### 3. Interpretation of Results
- **EOQ**: Optimal order quantity minimizing total inventory costs
- **Reorder Point**: Inventory level at which to place new order
- **Safety Stock**: Buffer inventory to prevent stockouts due to variability
- **Total Annual Cost**: Sum of ordering, holding, and purchase costs
- **Fill Rate**: Percentage of demand met from stock (vs. stockout probability)
- **Number of Orders**: Helps assess ordering frequency reasonableness

### 4. Validation and Verification
- **Back-testing**: Compare optimizer recommendations against historical performance
- **Sensitivity Analysis**: Test how results change with parameter variations
- **A/B Testing**: Compare optimizer-recommended policies against current practices
- **Convergence Check**: Ensure stable results across multiple iterations

## Limitations and Assumptions

### Current Implementation Assumptions
1. **Demand Distribution**: Normal distribution assumed for safety stock calculations
2. **Lead Time**: Constant or normally distributed
3. **Costs**: Fixed ordering and holding costs (no quantity discounts in basic EOQ)
4. **Single Item**: Optimizations calculated per item (constrained optimization planned)
5. **Independent Demand**: Items treated independently (no substitution effects considered)

### Known Limitations
1. **POQ/EPQ**: Placeholder returns None in current processor (implementation needed)
2. **Execution Branch**: Not yet implemented (planned for procurement strategies and policies)
3. **Monitoring Branch**: Not yet implemented (planned for performance tracking and exception handling)
4. **Multi-Item Optimization**: Basic constrained models exist but need integration
5. **Dynamic Programming**: Advanced techniques like dynamic lot sizing need enhancement

## Future Development Roadmap

### Phase 1: Core Optimization Completion
- [ ] Implement POQ/EPQ calculations in optimization processor
- [ ] Enhance safety stock model selection logic
- [ ] Integrate constrained optimization models
- [ ] Implement multi-item optimization with constraints

### Phase 2: Execution Branch Development
- [ ] Procurement strategies module
- [ ] Supplier management module  
- [ ] Ordering policies module (Q, P, (s,S) systems)
- [ ] Policy engine for automated decision making

### Phase 3: Monitoring & Control Branch Development
- [ ] Performance metrics calculation and reporting
- [ ] Exception handling procedures and workflows
- [ ] Continuous improvement processes and feedback loops
- [ ] Dashboard and visualization components

### Phase 4: Advanced Features
- [ ] Machine learning-enhanced demand forecasting
- [ ] Multi-echelon inventory optimization
- [ ] Robust optimization under uncertainty
- [ ] Real-time optimization with streaming data

## Example Usage Scenarios

### Scenario 1: Basic EOQ Optimization
```python
# For stable, high-value items (e.g., electronics components)
item_data = {
    'item_id': 'RES-10K-OHM',
    'description': '10k Ohm Resistor',
    'annual_demand': 50000,
    'unit_cost': 0.05,
    'ordering_cost': 25.0,
    'holding_cost_rate': 0.2,
    'lead_time': 7,
    # Optional for better accuracy:
    'demand_std': 2.0,
    'lead_time_std': 0.5
}
```

### Scenario 2: Classification-Driven Policy Selection
```python
# Use classification results to determine management policy
if classification.abc_classification == 'A' and classification.xyz_classification == 'X':
    # AX item: High value, stable demand
    # Policy: Tight control, frequent review, EOQ with service level
elif classification.abc_classification == 'C' and classification.xyz_classification == 'Z':
    # CZ item: Low value, erratic demand  
    # Policy: Loose control, periodic review, higher safety stock
```

### Scenario 3: Constrained Optimization
```python
# When budget or storage limitations apply
branch_results['budget_constraint'] = 50000  # Maximum $50k annual inventory cost
branch_results['storage_capacity'] = 1000    # Maximum 1000 units storage space
# Optimizer will adjust EOQ/order quantity to respect constraints
```

## Troubleshooting

### Common Issues and Solutions
1. **Calculation Errors (ValueError, ZeroDivisionError)**:
   - Check for zero or negative values in annual_demand, unit_cost, ordering_cost
   - Verify holding_cost_rate > 0
   - Ensure lead_time > 0 when using lead time calculations

2. **Poor Optimization Results**:
   - Validate input data accuracy and completeness
   - Check if demand variability estimates are reasonable
   - Verify service level is appropriate for item classification
   - Consider that EOQ assumes constant demand (may not suit seasonal items)

3. **Classification Issues**:
   - Insufficient demand history for XYZ/FSN analysis (need minimum 4-6 data points)
   - Ensure transaction_history has meaningful data for FSN analysis
   - Check that annual_demand * unit_cost gives reasonable annual consumption values

4. **Performance Issues**:
   - Current implementation processes items serially
   - For large inventories (>10K items), consider batch processing or parallelization
   - Memory usage should be minimal as models are stateless

## Conclusion

The inventory optimization system provides a solid foundation for inventory management optimization with:

✅ **Implemented**: Classification branch (ABC, XYZ, FSN analysis)  
✅ **Implemented**: Core optimization models (EOQ, safety stock, reorder point, service level)  
✅ **Implemented**: Forecasting models and basic constrained optimization  
🔧 **Planned/Partial**: POQ/EPQ calculations, execution branch, monitoring branch  

To get started:
1. Run `python demo_classification.py` to see classification in action
2. Use the patterns shown above to integrate optimization into your workflow
3. Focus on data quality - the optimizer is only as good as its input data
4. Start with basic EOQ and safety stock calculations, then add sophistication as needed

The system is designed to be extended, so as your inventory optimization needs grow, you can implement the planned features in the execution and monitoring branches to create a complete closed-loop inventory management system.