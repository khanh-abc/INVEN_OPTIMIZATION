#!/usr/bin/env python3
"""
Demonstration script for the Classification branch of the inventory optimization system.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

from branches.classification import create_classifier
from inventory_models import InventoryItem

def demo_classification():
    """Demonstrate classification functionality."""
    print("=== Inventory Optimization Classification Demo ===\n")
    
    # Create classifier
    classifier = create_classifier()
    print("✓ Classification branch processor created\n")
    
    # Create sample inventory items
    sample_items = [
        InventoryItem("ITEM001", "Laptop Computer", 500, 800.0, 25.0, 0.2, 5, 50.0, 2.0, 0.95),
        InventoryItem("ITEM002", "Mouse", 2000, 25.0, 5.0, 0.2, 2, 5.0, 0.5, 0.95),
        InventoryItem("ITEM003", "Monitor Cable", 5000, 5.0, 2.0, 0.2, 1, 0.0, 0.0, 0.95),
        InventoryItem("ITEM004", "Server", 50, 3000.0, 100.0, 0.15, 10, 100.0, 5.0, 0.99),
        InventoryItem("ITEM005", "Keyboard", 1500, 40.0, 8.0, 0.2, 3, 10.0, 1.0, 0.95),
    ]
    
    print("Sample Items:")
    for item in sample_items:
        print(f"  {item.item_id}: {item.description}")
        print(f"    Demand: {item.annual_demand}/yr, Cost: ${item.unit_cost}")
        print(f"    Annual Value: ${item.annual_demand * item.unit_cost:.2f}")
        print()
    
    # Test data for classification (simulating what would come from data validation/forecasting branches)
    test_data_samples = [
        {
            'item_id': 'ITEM001',
            'description': 'Laptop Computer',
            'annual_demand': 500,
            'unit_cost': 800.0,
            'ordering_cost': 25.0,
            'holding_cost_rate': 0.2,
            'lead_time': 5,
            'demand_history': [40, 45, 50, 55, 60, 48, 52, 47, 53, 49],  # Stable demand
            'transaction_history': [
                {'date': '2024-01-01', 'quantity': 10},
                {'date': '2024-01-15', 'quantity': 8},
                {'date': '2024-02-01', 'quantity': 12},
                {'date': '2024-02-15', 'quantity': 9},
            ]
        },
        {
            'item_id': 'ITEM002',
            'description': 'Mouse',
            'annual_demand': 2000,
            'unit_cost': 25.0,
            'ordering_cost': 5.0,
            'holding_cost_rate': 0.2,
            'lead_time': 2,
            'demand_history': [100, 200, 50, 300, 150, 100, 250, 75, 200, 125],  # Variable demand
            'transaction_history': [
                {'date': f'2024-01-{i:02d}', 'quantity': 20 + (i % 10)} for i in range(1, 31)
            ]
        },
        {
            'item_id': 'ITEM003',
            'description': 'Monitor Cable',
            'annual_demand': 5000,
            'unit_cost': 5.0,
            'ordering_cost': 2.0,
            'holding_cost_rate': 0.2,
            'lead_time': 1,
            'demand_history': [0, 0, 0, 100, 0, 0, 0, 0, 200, 0],  # Sporadic demand
            'transaction_history': [
                {'date': '2024-01-10', 'quantity': 50},
                {'date': '2024-01-20', 'quantity': 0},
                {'date': '2024-02-10', 'quantity': 100},
            ]
        }
    ]
    
    print("Classification Results:")
    print("-" * 50)
    
    for i, data in enumerate(test_data_samples):
        # Simulate having results from previous branches
        branch_results = {
            'data_collection_validation': {'success': True, 'data_quality_score': 0.95},
            'forecasting': {'forecast_accuracy': 0.87, 'selected_model': 'exponential_smoothing'}
        }
        
        # Process through classification branch
        result = classifier.process(data, branch_results)
        
        if result['success']:
            classification_result = result['classification']
            print(f"Item: {classification_result.item_id}")
            print(f"  Description: {data['description']}")
            print(f"  ABC Class: {classification_result.abc_classification.value}")
            print(f"  XYZ Class: {classification_result.xyz_classification.value if classification_result.xyz_classification else 'N/A'}")
            print(f"  FSN Class: {classification_result.fsn_classification.value if classification_result.fsn_classification else 'N/A'}")
            
            if classification_result.combined_abc_xyz:
                print(f"  ABC-XYZ: {classification_result.combined_abc_xyz}")
            if classification_result.combined_abc_fsn:
                print(f"  ABC-FSN: {classification_result.combined_abc_fsn}")
            
            print(f"  Annual Value: ${classification_result.annual_consumption_value:.2f}")
            if classification_result.demand_cv is not None:
                print(f"  Demand CV: {classification_result.demand_cv:.3f}")
            if classification_result.turnover_rate is not None:
                print(f"  Turnover Rate: {classification_result.turnover_rate:.2f}/day")
            print(f"  Processing Time: {result['processing_time']:.3f}s")
            print()
        else:
            print(f"✗ Failed to classify {data['item_id']}: {result.get('error', 'Unknown error')}\n")
    
    # Demonstrate individual analyzers
    print("Individual Analyzer Demonstrations:")
    print("-" * 40)
    
    from branches.classification import create_abc_analyzer, create_xyz_analyzer, create_fsn_analyzer, create_combined_classifier
    
    # ABC Analyzer
    abc_analyzer = create_abc_analyzer()
    abc_result = abc_analyzer.analyze_inventory(sample_items)
    print(f"ABC Analysis Summary:")
    print(f"  A Items: {abc_result['summary']['A']['count']} ({abc_result['summary']['A']['percentage_of_items']:.1f}%)")
    print(f"  B Items: {abc_result['summary']['B']['count']} ({abc_result['summary']['B']['percentage_of_items']:.1f}%)")
    print(f"  C Items: {abc_result['summary']['C']['count']} ({abc_result['summary']['C']['percentage_of_items']:.1f}%)")
    print()
    
    # Combined Classifier
    combined_classifier = create_combined_classifier()
    combinations = combined_classifier.get_all_possible_combinations()
    print(f"Possible Combinations:")
    print(f"  ABC-XYZ: {combinations['total_abc_xyz']} combinations")
    print(f"  ABC-FSN: {combinations['total_abc_fsn']} combinations")
    print()
    
    print("✓ Classification branch demonstration completed successfully!")

if __name__ == "__main__":
    demo_classification()
