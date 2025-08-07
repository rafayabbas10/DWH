import os
import sys
from data_generation.generate_dummy_data import populate_transactional_database
from etl.etl_process import DataWarehouseETL
from analysis.rolap_cube import ROLAPCube
from reports.business_reports import BusinessReports

def main():
    print("RETAIL SALES DATA WAREHOUSE PROJECT")
    print("=" * 50)
    
    try:
        print("\nStep 1: Generating transactional database with dummy data...")
        populate_transactional_database()
        
        print("\nStep 2: Running ETL process to populate data warehouse...")
        etl = DataWarehouseETL()
        etl.run_etl()
        etl.close_connections()
        
        print("\nStep 3: Creating ROLAP cubes for analysis...")
        cube = ROLAPCube()
        cube.create_all_cubes()
        
        print("\nStep 4: Running sample drill-down analyses...")
        print("\n--- Time Dimension Analysis ---")
        time_analysis = cube.drill_down_analysis('time')
        print(time_analysis.head())
        
        print("\n--- Product Dimension Analysis ---")
        product_analysis = cube.drill_down_analysis('product')
        print(product_analysis.head())
        
        print("\n--- Sample Slice and Dice (2024 Electronics) ---")
        slice_dice = cube.slice_and_dice_analysis(year=2024, category='Electronics')
        print(slice_dice.head())
        
        cube.close_connection()
        
        print("\nStep 5: Generating business reports...")
        reports = BusinessReports()
        all_reports = reports.generate_all_reports()
        reports.close_connection()
        
        print("\n" + "=" * 50)
        print("PROJECT COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        
        print("\nFiles created:")
        print("- transactional_db.sqlite (Source transactional database)")
        print("- data_warehouse.sqlite (Star schema data warehouse)")
        print("- Various Python scripts for ETL, analysis, and reporting")
        print("- SQL scripts for schema creation and sample queries")
        
        print("\nTo explore the data warehouse:")
        print("1. Use any SQLite browser to open 'data_warehouse.sqlite'")
        print("2. Run the sample queries in 'queries/sample_queries.sql'")
        print("3. Execute individual Python scripts for specific analyses")
        
    except Exception as e:
        print(f"Error occurred: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
