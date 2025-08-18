
"""
Sampath Food City Sales Data Analysis System
A comprehensive command-line interface for sales data analysis

Author: Data Labs (PVT) Ltd
Version: 1.0
"""

import csv
import json
import os
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import defaultdict
import statistics


# SOLID Principles Implementation

# Single Responsibility Principle - Each class has one responsibility
@dataclass
class SalesRecord:
    """Data class representing a single sales record"""
    transaction_id: str
    branch_id: str
    product_id: str
    product_name: str
    category: str
    price: float
    quantity: int
    total_amount: float
    transaction_date: str
    customer_id: str


# Interface Segregation Principle - Small, specific interfaces
class DataReader(ABC):
    """Abstract interface for data reading operations"""
    @abstractmethod
    def read_data(self, file_path: str) -> List[SalesRecord]:
        pass


class DataWriter(ABC):
    """Abstract interface for data writing operations"""
    @abstractmethod
    def write_report(self, data: Dict, file_path: str) -> None:
        pass


class AnalysisStrategy(ABC):
    """Strategy pattern interface for different analysis types"""
    @abstractmethod
    def analyze(self, data: List[SalesRecord]) -> Dict:
        pass


# Dependency Inversion Principle - Depend on abstractions, not concretions
class CSVDataReader(DataReader):
    """Concrete implementation for reading CSV data"""
    
    def read_data(self, file_path: str) -> List[SalesRecord]:
        """Read sales data from CSV file"""
        records = []
        try:
            with open(file_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    record = SalesRecord(
                        transaction_id=row['transaction_id'],
                        branch_id=row['branch_id'],
                        product_id=row['product_id'],
                        product_name=row['product_name'],
                        category=row['category'],
                        price=float(row['price']),
                        quantity=int(row['quantity']),
                        total_amount=float(row['total_amount']),
                        transaction_date=row['transaction_date'],
                        customer_id=row['customer_id']
                    )
                    records.append(record)
        except FileNotFoundError:
            print(f"Error: File {file_path} not found.")
            return []
        except Exception as e:
            print(f"Error reading data: {str(e)}")
            return []
        
        return records


class JSONReportWriter(DataWriter):
    """Concrete implementation for writing JSON reports"""
    
    def write_report(self, data: Dict, file_path: str) -> None:
        """Write analysis report to JSON file"""
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=2, default=str)
            print(f"Report saved to {file_path}")
        except Exception as e:
            print(f"Error writing report: {str(e)}")


# Strategy Pattern Implementation for different analysis types
class MonthlyBranchAnalysis(AnalysisStrategy):
    """Strategy for monthly branch sales analysis"""
    
    def analyze(self, data: List[SalesRecord]) -> Dict:
        """Analyze monthly sales by branch"""
        branch_data = defaultdict(lambda: defaultdict(float))
        
        for record in data:
            date_obj = datetime.strptime(record.transaction_date, '%Y-%m-%d')
            month_key = f"{date_obj.year}-{date_obj.month:02d}"
            branch_data[record.branch_id][month_key] += record.total_amount
        
        return dict(branch_data)


class PriceAnalysis(AnalysisStrategy):
    """Strategy for product price analysis"""
    
    def analyze(self, data: List[SalesRecord]) -> Dict:
        """Analyze price statistics for each product"""
        product_prices = defaultdict(list)
        
        for record in data:
            product_prices[record.product_name].append(record.price)
        
        price_analysis = {}
        for product, prices in product_prices.items():
            price_analysis[product] = {
                'min_price': min(prices),
                'max_price': max(prices),
                'avg_price': statistics.mean(prices),
                'price_variance': statistics.variance(prices) if len(prices) > 1 else 0
            }
        
        return price_analysis


class WeeklyAnalysis(AnalysisStrategy):
    """Strategy for weekly sales analysis"""
    
    def analyze(self, data: List[SalesRecord]) -> Dict:
        """Analyze weekly sales across the network"""
        weekly_data = defaultdict(float)
        
        for record in data:
            date_obj = datetime.strptime(record.transaction_date, '%Y-%m-%d')
            # Get the start of the week (Monday)
            start_of_week = date_obj - timedelta(days=date_obj.weekday())
            week_key = start_of_week.strftime('%Y-%m-%d')
            weekly_data[week_key] += record.total_amount
        
        return dict(weekly_data)


class ProductPreferenceAnalysis(AnalysisStrategy):
    """Strategy for product preference analysis"""
    
    def analyze(self, data: List[SalesRecord]) -> Dict:
        """Analyze product preferences by category and quantity sold"""
        product_stats = defaultdict(lambda: {'quantity': 0, 'revenue': 0, 'transactions': 0})
        category_stats = defaultdict(lambda: {'quantity': 0, 'revenue': 0})
        
        for record in data:
            product_stats[record.product_name]['quantity'] += record.quantity
            product_stats[record.product_name]['revenue'] += record.total_amount
            product_stats[record.product_name]['transactions'] += 1
            
            category_stats[record.category]['quantity'] += record.quantity
            category_stats[record.category]['revenue'] += record.total_amount
        
        return {
            'by_product': dict(product_stats),
            'by_category': dict(category_stats)
        }


class SalesDistributionAnalysis(AnalysisStrategy):
    """Strategy for sales amount distribution analysis"""
    
    def analyze(self, data: List[SalesRecord]) -> Dict:
        """Analyze distribution of total sales amounts"""
        amounts = [record.total_amount for record in data]
        
        if not amounts:
            return {}
        
        amounts.sort()
        n = len(amounts)
        
        return {
            'total_transactions': n,
            'total_revenue': sum(amounts),
            'mean_amount': statistics.mean(amounts),
            'median_amount': statistics.median(amounts),
            'min_amount': min(amounts),
            'max_amount': max(amounts),
            'standard_deviation': statistics.stdev(amounts) if n > 1 else 0,
            'quartiles': {
                'q1': amounts[n//4] if n > 4 else amounts[0],
                'q2': statistics.median(amounts),
                'q3': amounts[3*n//4] if n > 4 else amounts[-1]
            }
        }


# Open/Closed Principle - Open for extension, closed for modification
class AnalysisEngine:
    """Main analysis engine that can be extended with new analysis strategies"""
    
    def __init__(self, data_reader: DataReader, report_writer: DataWriter):
        self.data_reader = data_reader
        self.report_writer = report_writer
        self.strategies = {
            'monthly_branch': MonthlyBranchAnalysis(),
            'price': PriceAnalysis(),
            'weekly': WeeklyAnalysis(),
            'preference': ProductPreferenceAnalysis(),
            'distribution': SalesDistributionAnalysis()
        }
    
    def add_strategy(self, name: str, strategy: AnalysisStrategy) -> None:
        """Add new analysis strategy (Open for extension)"""
        self.strategies[name] = strategy
    
    def run_analysis(self, data_file: str, analysis_type: str) -> Optional[Dict]:
        """Execute specified analysis on data"""
        if analysis_type not in self.strategies:
            print(f"Analysis type '{analysis_type}' not supported.")
            return None
        
        # Read data
        data = self.data_reader.read_data(data_file)
        if not data:
            print("No data available for analysis.")
            return None
        
        # Perform analysis
        strategy = self.strategies[analysis_type]
        results = strategy.analyze(data)
        
        return results
    
    def run_all_analyses(self, data_file: str, output_dir: str = "reports") -> None:
        """Run all available analyses and save reports"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        data = self.data_reader.read_data(data_file)
        if not data:
            print("No data available for analysis.")
            return
        
        print(f"Processing {len(data)} sales records...")
        
        for analysis_name, strategy in self.strategies.items():
            print(f"Running {analysis_name} analysis...")
            results = strategy.analyze(data)
            
            report_data = {
                'analysis_type': analysis_name,
                'generated_at': datetime.now().isoformat(),
                'total_records_analyzed': len(data),
                'results': results
            }
            
            output_file = os.path.join(output_dir, f"{analysis_name}_report.json")
            self.report_writer.write_report(report_data, output_file)


# Command Line Interface
class SalesAnalysisCLI:
    """Command-line interface for the sales analysis system"""
    
    def __init__(self):
        self.engine = AnalysisEngine(
            CSVDataReader(),
            JSONReportWriter()
        )
    
    def display_menu(self) -> None:
        """Display the main menu"""
        print("\n" + "="*60)
        print("    SAMPATH FOOD CITY - SALES DATA ANALYSIS SYSTEM")
        print("="*60)
        print("1. Monthly Sales Analysis by Branch")
        print("2. Product Price Analysis")
        print("3. Weekly Sales Analysis")
        print("4. Product Preference Analysis")
        print("5. Sales Distribution Analysis")
        print("6. Run All Analyses")
        print("7. Generate Sample Data")
        print("0. Exit")
        print("="*60)
    
    def get_user_choice(self) -> str:
        """Get user menu choice"""
        return input("Enter your choice (0-7): ").strip()
    
    def run_single_analysis(self, analysis_type: str) -> None:
        """Run a single analysis"""
        data_file = input("Enter CSV data file path (or press Enter for 'sales_data.csv'): ").strip()
        if not data_file:
            data_file = "sales_data.csv"
        
        results = self.engine.run_analysis(data_file, analysis_type)
        if results:
            print(f"\nAnalysis Results for {analysis_type}:")
            print(json.dumps(results, indent=2, default=str))
            
            save_report = input("\nSave report to file? (y/n): ").strip().lower()
            if save_report == 'y':
                output_dir = "reports"
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
                
                report_data = {
                    'analysis_type': analysis_type,
                    'generated_at': datetime.now().isoformat(),
                    'results': results
                }
                
                output_file = os.path.join(output_dir, f"{analysis_type}_report.json")
                self.engine.report_writer.write_report(report_data, output_file)
    
    def run_all_analyses(self) -> None:
        """Run all available analyses"""
        data_file = input("Enter CSV data file path (or press Enter for 'sales_data.csv'): ").strip()
        if not data_file:
            data_file = "sales_data.csv"
        
        self.engine.run_all_analyses(data_file)
        print("\nAll analyses completed. Check the 'reports' directory for results.")
    
    def generate_sample_data(self) -> None:
        """Generate sample CSV data for testing"""
        generator = SampleDataGenerator()
        filename = input("Enter filename for sample data (or press Enter for 'sales_data.csv'): ").strip()
        if not filename:
            filename = "sales_data.csv"
        
        num_records = input("Enter number of records to generate (or press Enter for 1000): ").strip()
        try:
            num_records = int(num_records) if num_records else 1000
        except ValueError:
            num_records = 1000
        
        generator.generate_sample_data(filename, num_records)
        print(f"Sample data with {num_records} records generated in {filename}")
    
    def run(self) -> None:
        """Main CLI loop"""
        print("Welcome to Sampath Food City Sales Analysis System")
        
        while True:
            self.display_menu()
            choice = self.get_user_choice()
            
            if choice == '0':
                print("Thank you for using Sales Analysis System!")
                break
            elif choice == '1':
                self.run_single_analysis('monthly_branch')
            elif choice == '2':
                self.run_single_analysis('price')
            elif choice == '3':
                self.run_single_analysis('weekly')
            elif choice == '4':
                self.run_single_analysis('preference')
            elif choice == '5':
                self.run_single_analysis('distribution')
            elif choice == '6':
                self.run_all_analyses()
            elif choice == '7':
                self.generate_sample_data()
            else:
                print("Invalid choice. Please enter a number between 0 and 7.")
            
            if choice != '0':
                input("\nPress Enter to continue...")


# Sample Data Generator (Clean Code - Single Responsibility)
class SampleDataGenerator:
    """Utility class for generating sample CSV data"""
    
    def __init__(self):
        self.branches = ['BR001', 'BR002', 'BR003', 'BR004', 'BR005']
        self.products = [
            ('P001', 'Rice 5kg', 'Grains', 850.00),
            ('P002', 'Bread White', 'Bakery', 120.00),
            ('P003', 'Milk 1L', 'Dairy', 250.00),
            ('P004', 'Chicken 1kg', 'Meat', 680.00),
            ('P005', 'Apple 1kg', 'Fruits', 420.00),
            ('P006', 'Onion 1kg', 'Vegetables', 180.00),
            ('P007', 'Tea Bags', 'Beverages', 320.00),
            ('P008', 'Cooking Oil', 'Cooking', 450.00),
            ('P009', 'Sugar 1kg', 'Grains', 190.00),
            ('P010', 'Eggs 12pc', 'Dairy', 300.00)
        ]
    
    def generate_sample_data(self, filename: str, num_records: int) -> None:
        """Generate sample CSV data"""
        import random
        from datetime import datetime, timedelta
        
        # Generate date range for the last 3 months
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        
        with open(filename, 'w', newline='', encoding='utf-8') as file:
            fieldnames = [
                'transaction_id', 'branch_id', 'product_id', 'product_name',
                'category', 'price', 'quantity', 'total_amount',
                'transaction_date', 'customer_id'
            ]
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            
            for i in range(num_records):
                product = random.choice(self.products)
                quantity = random.randint(1, 5)
                
                # Add some price variation (±10%)
                base_price = product[3]
                price_variation = random.uniform(-0.1, 0.1)
                price = round(base_price * (1 + price_variation), 2)
                
                total_amount = round(price * quantity, 2)
                
                # Random date within the last 3 months
                random_days = random.randint(0, 90)
                transaction_date = (start_date + timedelta(days=random_days)).strftime('%Y-%m-%d')
                
                record = {
                    'transaction_id': f"T{i+1:06d}",
                    'branch_id': random.choice(self.branches),
                    'product_id': product[0],
                    'product_name': product[1],
                    'category': product[2],
                    'price': price,
                    'quantity': quantity,
                    'total_amount': total_amount,
                    'transaction_date': transaction_date,
                    'customer_id': f"C{random.randint(1, 500):04d}"
                }
                writer.writerow(record)


# Main application entry point
if __name__ == "__main__":
    # Liskov Substitution Principle - Objects can be replaced by their subtypes
    cli = SalesAnalysisCLI()
    cli.run()
