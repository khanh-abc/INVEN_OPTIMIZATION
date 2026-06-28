# Adapting the Inventory Optimizer to Your Dataset

This guide explains how to modify the inventory optimization system to work with different dataset structures, including additional columns, different column names, or new data factors.

## System Flexibility Overview

The inventory optimizer is designed with flexibility in mind:
- **Core Data Structure**: Defined in `inventory_models.py` (InventoryItem class)
- **Data Extraction**: Processors extract data from dictionaries using configurable keys
- **Modular Design**: Each branch can be extended independently
- **Backward Compatibility**: Changes can be made without breaking existing functionality

## Step-by-Step Adaptation Process

### 1. Analyze Your Dataset Structure

First, map your dataset columns to the system's expected fields:

| Your Dataset Column | System Field | Description | Required? |
|---------------------|--------------|-------------|-----------|
| `item_id` or `SKU` | `item_id` | Unique item identifier | Yes |
| `description` or `product_name` | `description` | Item description | Yes |
| `annual_qty` or `total_sold` | `annual_demand` | Units demanded per year | Yes |
| `cost` or `unit_price` | `unit_cost` | Cost per unit | Yes |
| `order_fee` or `processing_cost` | `ordering_cost` | Cost per order | Yes |
| `hold_rate` or `carrying_cost` | `holding_cost_rate` | Holding cost as fraction of unit cost | Yes |
| `lead_days` or `supply_time` | `lead_time` | Lead time in days | Recommended |
| `demand_volatility` or `demand_std` | `demand_std` | Standard deviation of daily demand | Optional |
| `lead_time_variability` | `lead_time_std` | Standard deviation of lead time | Optional |
| `service_target` or `fill_rate_goal` | `service_level` | Desired service level (0-1) | Optional |
| `category` or `product_line` | *(new field)* | Product category for segmentation | Optional |
| `supplier_id` or `vendor` | *(new field)* | Supplier/vendor identifier | Optional |
| `weight` or `volume` | *(new field)* | Physical dimensions for storage calculations | Optional |
| `shelf_life` or `expiry_days` | *(new field)* | Perishability factor | Optional |

### 2. Modifying the Core InventoryItem Class

Edit `inventory_models.py` to add your new fields:

```python
@dataclass
class InventoryItem:
    """Represents an inventory item with basic attributes"""
    item_id: str
    description: str
    annual_demand: float  # Units per year
    unit_cost: float      # Cost per unit
    ordering_cost: float  # Cost per order
    holding_cost_rate: float  # Holding cost as fraction of unit cost per year
    lead_time: float      # Lead time in days
    lead_time_std: float = 0.0  # Standard deviation of lead time
    demand_std: float = 0.0     # Standard deviation of demand (daily)
    service_level: float = 0.95 # Desired service level (probability of no stockout)
    
    # === ADD YOUR NEW FIELDS HERE ===
    category: str = ""           # Product category
    supplier_id: str = ""        # Supplier identifier
    weight_per_unit: float = 0.0 # Weight per unit (for storage calculations)
    volume_per_unit: float = 0.0 # Volume per unit (for storage calculations)
    shelf_life_days: int = 0     # Shelf life in days (for perishable items)
    # =================================

    def __post_init__(self):
        """Calculate derived values"""
        self.annual_holding_cost = self.unit_cost * self.holding_cost_rate
        
        # === ADD DERIVED CALCULATIONS FOR NEW FIELDS ===
        # Example: Calculate annual storage volume needed
        self.annual_storage_volume = self.volume_per_unit * self.annual_demand
        # ===============================================
```

### 3. Updating Processor Data Extraction Methods

Modify the `_create_inventory_item` methods in each branch processor to map your dataset columns:

#### In Classification Branch Processor (`branches/classification/classifier.py`):
```python
def _create_inventory_item(self, data: Dict[str, Any]) -> InventoryItem:
    """Create InventoryItem from data dictionary."""
    # Map your dataset column names to system fields
    return InventoryItem(
        item_id=data.get('item_id') or data.get('SKU') or data.get('Item_ID', 'UNKNOWN'),
        description=data.get('description') or data.get('product_name') or data.get('Description', 'No description'),
        annual_demand=float(data.get('annual_demand') or data.get('annual_qty') or data.get('Total_Sold', 0)),
        unit_cost=float(data.get('unit_cost') or data.get('cost') or data.get('Unit_Cost', 0)),
        ordering_cost=float(data.get('ordering_cost') or data.get('order_fee') or data.get('Processing_Cost', 0)),
        holding_cost_rate=float(data.get('holding_cost_rate') or data.get('hold_rate') or data.get('Carrying_Cost', 0.2)),
        lead_time=float(data.get('lead_time') or data.get('lead_days') or data.get('Supply_Time', 0)),
        lead_time_std=float(data.get('lead_time_std') or data.get('lead_time_variability') or data.get('Lead_Time_Std', 0)),
        demand_std=float(data.get('demand_std') or data.get('demand_volatility') or data.get('Demand_Std', 0)),
        service_level=float(data.get('service_level') or data.get('service_target') or data.get('Fill_Rate_Goal', 0.95)),
        
        # Map your new fields
        category=data.get('category') or data.get('product_line') or data.get('Category', ""),
        supplier_id=data.get('supplier_id') or data.get('vendor') or data.get('Supplier_ID', ""),
        weight_per_unit=float(data.get('weight_per_unit') or data.get('weight') or data.get('Weight_Per_Unit', 0)),
        volume_per_unit=float(data.get('volume_per_unit') or data.get('volume') or data.get('Volume_Per_Unit', 0)),
        shelf_life_days=int(data.get('shelf_life_days') or data.get('shelf_life') or data.get('Shelf_Life', 0))
    )
```

#### In Optimization Branch Processor (`branches/optimization/processor.py`):
Apply the same pattern to the `_create_inventory_item` method there.

### 4. Extending Functionality to Use New Fields

Once your new fields are in InventoryItem, you can use them in your analyses:

#### Example: Using Category for Segmented Analysis
In the classification branch, you might want to perform ABC analysis within each category:
```python
# In your classification analyzer or a new method
def classify_items_by_category(self, items: List[InventoryItem]) -> Dict[str, Dict[str, ItemClassification]]:
    """Classify items using ABC analysis within each category."""
    # Group items by category
    items_by_category = {}
    for item in items:
        cat = item.category if item.category else "UNCATEGORIZED"
        if cat not in items_by_category:
            items_by_category[cat] = []
        items_by_category[cat].item
    
    # Perform ABC analysis within each category
    category_classifications = {}
    for category, category_items in items_by_category.items():
        category_classifications[category] = self.abc_analyzer.classify_items(category_items)
    
    return category_classifications
```

#### Example: Using Weight/Volume for Storage-Constrained Optimization
In the optimization branch, you could add storage constraints:
```python
# In your optimization processor, extend the constrained model usage
def _apply_storage_constraints(self, item: InventoryItem, base_eoq: float, 
                              branch_results: Dict[str, Any]) -> float:
    """Apply storage volume/weight constraints to EOQ."""
    max_storage_volume = branch_results.get('max_storage_volume')  # From your dataset or config
    max_storage_weight = branch_results.get('max_storage_weight')
    
    if max_storage_volume and item.volume_per_unit > 0:
        max_qty_by_volume = max_storage_volume / item.volume_per_unit
        base_eoq = min(base_eoq, max_qty_by_volume)
    
    if max_storage_weight and item.weight_per_unit > 0:
        max_qty_by_weight = max_storage_weight / item.weight_per_unit
        base_eoq = min(base_eoq, max_qty_by_weight)
    
    return base_eoq
```

### 5. Handling Completely Different Data Structures

If your dataset has a fundamentally different structure (e.g., transactional data instead of aggregated annual data), you may need to:

#### Option A: Pre-process your data
Create a data preparation script that converts your raw data into the format expected by the optimizer:
```python
def prepare_inventory_data(raw_data: List[Dict]) -> List[Dict]:
    """Convert raw transactional data to inventory item format."""
    # Aggregate transaction data to get annual demand per item
    aggregated = {}
    for transaction in raw_data:
        item_id = transaction['item_id']
        if item_id not in aggregated:
            aggregated[item_id] = {
                'item_id': item_id,
                'description': transaction.get('description', ''),
                'annual_demand': 0,
                'total_cost': 0,
                'order_count': 0,
                # ... other accumulators
            }
        
        # Accumulate values
        aggregated[item_id]['annual_demand'] += transaction['quantity']
        aggregated[item_id]['total_cost'] += transaction['quantity'] * transaction['unit_price']
        aggregated[item_id]['order_count'] += 1
    
    # Convert to inventory item format
    inventory_items = []
    for item_id, data in aggregated.items():
        # Calculate unit cost from total cost and quantity
        unit_cost = data['total_cost'] / data['annual_demand'] if data['annual_demand'] > 0 else 0
        
        inventory_items.append({
            'item_id': item_id,
            'description': data['description'],
            'annual_demand': data['annual_demand'],
            'unit_cost': unit_cost,
            # ... calculate or estimate other fields
        })
    
    return inventory_items
```

#### Option B: Create Specialized Processors
Create specialized processors that inherit from the base ones and override the data extraction methods:
```python
# In a new file: branches/classification/transactional_classifier.py
from branches.classification.classifier import ClassifierProcessor

class TransactionalClassifier(ClassifierProcessor):
    """Classifier that works with transactional data instead of pre-aggregated data."""
    
    def _create_inventory_item(self, transaction_data: Dict[str, Any]) -> InventoryItem:
        """Extract inventory item data from a batch of transactions."""
        # This would need access to a collection of transactions for the same item
        # Implementation depends on how you pass transaction batches
        pass
```

### 6. Maintaining Compatibility Across Your 4-Phase Worktree Setup

Since you have 4 separate worktrees for different phases, here's how to manage changes:

#### Option A: Make Changes in Each Relevant Worktree
If your dataset changes affect multiple phases:
1. **Phase 4 (Classification)**: Update InventoryItem and classification processors
2. **Phase 5 (Optimization)**: Update InventoryItem and optimization processors  
3. **Phase 6 (Execution)**: Update if execution phase uses the new fields
4. **Phase 7 (Monitoring)**: Update if monitoring phase uses the new fields

#### Option B: Make Changes in Main Repository First
1. Make all dataset adaptation changes in the main repository
2. Then propagate to worktrees using:
   ```bash
   # From each worktree
   git fetch origin
   git merge origin/main  # or rebase
   ```

#### Option C: Use Feature Branches for Dataset Adaptation
1. Create a dataset-adaptation branch in main: `git checkout -b dataset-adaptation`
2. Make all your changes there
3. Merge to main when complete
4. Update each worktree from main

### 7. Validation and Testing

After making changes:

1. **Test with Sample Data**:
   ```python
   # Create a test script that uses your actual dataset format
   test_item = {
       'SKU': 'PROD-001',
       'product_name': 'Wireless Headphones',
       'annual_qty': 5000,
       'cost': 29.99,
       'order_fee': 15.00,
       'hold_rate': 0.25,
       'lead_days': 14,
       'Category': 'Electronics',
       'vendor': 'SUPP-042'
   }
   
   # Process through your adapted classifiers/optimizers
   ```

2. **Verify Field Mapping**:
   - Check that all your dataset columns are correctly mapped
   - Verify that default values are handled appropriately
   - Ensure required fields have values or provide sensible defaults

3. **Test Edge Cases**:
   - Missing optional fields
   - Invalid data types (strings where numbers expected)
   - Empty datasets
   - Duplicate item IDs

### 8. Best Practices for Dataset Adaptation

1. **Use Defensive Programming**:
   ```python
   # Instead of:
   annual_demand = float(data['annual_demand'])
   
   # Use:
   annual_demand = float(data.get('annual_demand', 0) or 0)
   ```

2. **Log Mapping Issues**:
   ```python
   if 'annual_demand' not in data and 'annual_qty' not in data:
       logger.warning(f"No demand field found for item {data.get('item_id', 'UNKNOWN')}")
   ```

3. **Maintain a Data Dictionary**:
   Keep a document mapping your dataset columns to system fields for reference.

4. **Consider Configuration Files**:
   For frequent dataset changes, create a configuration file that specifies:
   ```yaml
   field_mapping:
     item_id: ['item_id', 'SKU', 'Item_ID']
     annual_demand: ['annual_demand', 'annual_qty', 'Total_Sold']
     # ...
   ```

5. **Version Your Adaptations**:
   If you work with multiple dataset formats, consider creating versioned adapters:
   ```python
   class DatasetV1Adapter:
       # Maps version 1 dataset format
   
   class DatasetV2Adapter:
       # Maps version 2 dataset format
   ```

### 9. Example: Adapting to a Retail Sales Dataset

Let's say your dataset has these columns:
- `Transaction_ID`, `Date`, `SKU`, `Product_Name`, `Quantity_Sold`, `Unit_Price`, `Discount_Pct`, `Store_ID`, `Region`, `Supplier_Name`, `Category`, `Sub_Category`

Here's how you'd adapt:

#### Step 1: Update InventoryItem (`inventory_models.py`)
```python
@dataclass
class InventoryItem:
    # ... existing fields ...
    sku: str = ""                    # Store keeping unit
    product_name: str = ""           # Detailed product name
    average_unit_price: float = 0.0  # Average selling price
    average_discount_pct: float = 0.0 # Average discount percentage
    store_id: str = ""               # Store identifier
    region: str = ""                 # Sales region
    supplier_name: str = ""          # Supplier name
    category: str = ""               # Product category
    sub_category: str = ""           # Product sub-category
    
    # Calculate annual demand from monthly/weekly data if needed
```

#### Step 2: Update Processor (`classifier.py`)
```python
def _create_inventory_item(self, data: Dict[str, Any]) -> InventoryItem:
    # For transactional data, you'd need to aggregate first
    # This example assumes pre-aggregated monthly data per SKU
    return InventoryItem(
        item_id=data.get('SKU', 'UNKNOWN'),
        description=data.get('Product_Name', 'Unknown Product'),
        annual_demand=float(data.get('Quantity_Sold', 0)) * 12,  # Monthly to annual
        unit_cost=float(data.get('Unit_Price', 0)) * (1 - float(data.get('Discount_Pct', 0)) / 100),
        # Estimate ordering cost (you might need to calculate this separately)
        ordering_cost=float(data.get('Ordering_Cost', 25.0)),
        holding_cost_rate=float(data.get('Holding_Cost_Rate', 0.2)),
        # ... map other fields as available ...
        sku=data.get('SKU', ''),
        product_name=data.get('Product_Name', ''),
        average_unit_price=float(data.get('Unit_Price', 0)),
        average_discount_pct=float(data.get('Discount_Pct', 0)),
        store_id=data.get('Store_ID', ''),
        region=data.get('Region', ''),
        supplier_name=data.get('Supplier_Name', ''),
        category=data.get('Category', ''),
        sub_category=data.get('Sub_Category', '')
    )
```

### 10. Troubleshooting Common Issues

**Issue**: "KeyError: 'annual_demand'" when processing data
- **Solution**: Check your field mapping - ensure at least one of the possible column names exists in your data

**Issue**: "ValueError: could not convert string to float" 
- **Solution**: Check for non-numeric values in numeric fields; add data cleaning:
  ```python
  annual_demand_raw = data.get('annual_demand', '0')
  annual_demand = float(''.join(filter(str.isdigit, str(annual_demand_raw)))) or 0
  ```

**Issue**: New fields not appearing in results
- **Solution**: Verify you added the fields to both InventoryItem AND the _create_inventory_item methods in all relevant processors

**Issue**: Calculations seem wrong after adding new fields
- **Solution**: Check your __post_init__ method for any derived calculations that might need updating

## Conclusion

The inventory optimizer is designed to be adaptable to different dataset structures. By:

1. **Understanding the core data structure** (InventoryItem class)
2. **Mapping your dataset columns** to system fields
3. **Updating the data extraction methods** in processors
4. **Extending functionality** to use your new fields where relevant
5. **Maintaining compatibility** across your phased worktree setup

You can successfully adapt the system to work with virtually any inventory-related dataset.

Remember to:
- Start with the minimum required fields
- Add optional fields as needed for enhanced functionality
- Test thoroughly with your actual data
- Document your field mappings for future reference
- Consider whether changes should be made in specific phases or across all phases

Your 4-phase worktree setup allows you to develop and test these adaptations in isolation before integrating them across the full system.