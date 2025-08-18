
"""
Automated Testing Framework for Sales Analysis System
Comprehensive test suite implementing various testing strategies

Testing Types Implemented:
- Unit Testing
- Integration Testing
- Performance Testing
- Data Validation Testing
"""

import unittest
import os
import tempfile
import json
import csv
import time
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import sys

# Import the main application modules
# (In practice, these would be separate files)
sys.path.append('.')


class TestSalesRecord(unittest.TestCase):
    """Unit tests for SalesRecord data class"""
    
    def setUp(self):
        """Set up test fixtures"""
        from sales_analysis_main import SalesRecord
        self.sales_record = SalesRecord(
            transaction_id="T000001",
            branch_id="BR001",
            product_id="P001",
            product_name="Rice 5kg",
            category="Grains",
            price=850.00,
            quantity=2,
            total_amount=1700.00,
            transaction_date="2024-01-15",
            customer_id="C0001"
        )
    
    def test_sales_record_creation(self):
        """Test SalesRecord object creation"""
        self.assertEqual(self.sales_record.transaction_id, "T000001")
        self.assertEqual(self.sales_record.branch_id, "BR001")
        self.assertEqual(self.sales_record.price, 850.00)
        self.assertEqual(self.sales_record.quantity, 2)
        self.assertEqual(self.sales_record.total_amount, 1700.00)
    
    def test_sales_record_data_types(self):
        """Test correct data types in SalesRecord"""
        self.assertIsInstance(self.sales_record.price, float)
        self.assertIsInstance(self.sales_record.quantity, int)
        self.assertIsInstance(self.sales_record.total_amount, float)
        self.assertIsInstance(self.sales_record.transaction_id, str)


class TestCSVDataReader(unittest.TestCase):
    """Unit tests for CSV data reading functionality"""
    
    def setUp(self):
        """Set up test fixtures with temporary CSV file"""
        from sales_analysis_main import CSVDataReader
        self.reader = CSVDataReader()
        self.test_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        
        # Write test data
        fieldnames = [
            'transaction_id', 'branch_id', 'product_id', 'product_name',
            'category', 'price', 'quantity', 'total_amount',
            'transaction_date', 'customer_id'
        ]
        writer = csv.DictWriter(self.test_file, fieldnames=fieldnames)
        writer.writeheader()
        
        test_data = [
            {
                'transaction_id': 'T000001',
                'branch_id': 'BR001',
                'product_id': 'P001',
                'product_name': 'Rice 5kg',
                'category': 'Grains',
                'price': '850.00',
                'quantity': '2',
                'total_amount': '1700.00',
                'transaction_date': '2024-01-15',
                'customer_id': 'C0001'
            },
            {
                'transaction_id': 'T000002',
                'branch_id': 'BR002',
                'product_id': 'P002',
                'product_name': 'Bread White',
                'category': 'Bakery',
                'price': '120.00',
                'quantity': '1',
                'total_amount': '120.00',
                'transaction_date': '2024-01-16',
                'customer_id': 'C0002'
            }
        ]
        
        for row in test_data:
            writer.writerow(row)
        
        self.test_file.close()
    
    def tearDown(self):
        """Clean up test fixtures"""
        os.unlink(self.test_file.name)
    
    def test_read_valid_csv(self):
        """Test reading valid CSV file"""
        records = self.reader.read_data(self.test_file.name)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0].transaction_id, 'T000001')
        self.assertEqual(records[0].price, 850.00)
        self.assertEqual(records[0].quantity, 2)
    
    def test_read_nonexistent_file(self):
        """Test handling of non-existent file"""
        records = self.reader.read_data('nonexistent.csv')
        self.assertEqual(len(records), 0)
    
    def test_data_type_conversion(self):
        """Test proper data type conversion"""
        records = self.reader.read_data(self.test_file.name)
        self.assertIsInstance(records[0].price, float)
        self.assertIsInstance(records[0].quantity, int)
        self.assertIsInstance(records[0].total_amount, float)


class TestAnalysisStrategies(unittest.TestCase):
    """Unit tests for analysis strategy classes"""
    
    def setUp(self):
        """Set up test data"""
        from sales_analysis_main import SalesRecord, MonthlyBranchAnalysis, PriceAnalysis
        self.test_data = [
            SalesRecord(
                transaction_id="T000001",
                branch_id="BR001",
                product_id="P001",
                product_name="Rice 5kg",
                category="Grains",
                price=850.00,
                quantity=2,
                total_amount=1700.00,
                transaction_date="2024-01-15",
                customer_id="C0001"
            ),
            SalesRecord(
                transaction_id="T000002",
                branch_id="BR001",
                product_id="P001",
                product_name="Rice 5kg",
                category="Grains",
                price=860.00,
                quantity=1,
                total_amount=860.00,
                transaction_date="2024-01-20",
                customer_id="C0002"
            ),
            SalesRecord(
                transaction_id="T000003",
                branch_id="BR002",
                product_id="P002",
                product_name="Bread White",
                category="Bakery",
                price=120.00,
                quantity=3,
                total_amount=360.00,
                transaction_date="2024-02-01",
                customer_id="C0003"
            )
        ]
        
        self.monthly_analysis = MonthlyBranchAnalysis()
        self.price_analysis = PriceAnalysis()
    
    def test_monthly_branch_analysis(self):
        """Test monthly branch analysis strategy"""
        results = self.monthly_analysis.analyze(self.test_data)
        
        # Check that branches are correctly identified
        self.assertIn("BR001", results)
        self.assertIn("BR002", results)
        
        # Check monthly totals
        self.assertEqual(results["BR001"]["2024-01"], 2560.00)  # 1700 + 860
        self.assertEqual(results["BR002"]["2024-02"], 360.00)
    
    def test_price_analysis(self):
        """Test price analysis strategy"""
        results = self.price_analysis.analyze(self.test_data)
        
        # Check Rice price analysis
        rice_analysis = results["Rice 5kg"]
        self.assertEqual(rice_analysis["min_price"], 850.00)
        self.assertEqual(rice_analysis["max_price"], 860.00)
        self.assertEqual(rice_analysis["avg_price"], 855.00)
        
        # Check Bread price analysis
        bread_analysis = results["Bread White"]
        self.assertEqual(bread_analysis["min_price"], 120.00)
        self.assertEqual(bread_analysis["max_price"], 120.00)
        self.assertEqual(bread_analysis["avg_price"], 120.00)
    
    def test_empty_data_handling(self):
        """Test analysis with empty data"""
        empty_results = self.monthly_analysis.analyze([])
        self.assertEqual(len(empty_results), 0)
        
        empty_price_results = self.price_analysis.analyze([])
        self.assertEqual(len(empty_price_results), 0)


class TestAnalysisEngine(unittest.TestCase):
    """Integration tests for AnalysisEngine"""
    
    def setUp(self):
        """Set up test fixtures"""
        from sales_analysis_main import AnalysisEngine, CSVDataReader, JSONReportWriter
        self.engine = AnalysisEngine(
            CSVDataReader(),
            JSONReportWriter()
        )
    
    def test_engine_initialization(self):
        """Test proper engine initialization"""
        self.assertIsNotNone(self.engine.data_reader)
        self.assertIsNotNone(self.engine.report_writer)
        self.assertEqual(len(self.engine.strategies), 5)
    
    def test_add_strategy(self):
        """Test adding new analysis strategy"""
        from sales_analysis_main import AnalysisStrategy
        
        class TestStrategy(AnalysisStrategy):
            def analyze(self, data):
                return {"test": "result"}
        
        initial_count = len(self.engine.strategies)
        self.engine.add_strategy("test", TestStrategy())
        self.assertEqual(len(self.engine.strategies), initial_count + 1)
        self.assertIn("test", self.engine.strategies)
    
    def test_unsupported_analysis_type(self):
        """Test handling of unsupported analysis type"""
        result = self.engine.run_analysis("dummy.csv", "unsupported_type")
        self.assertIsNone(result)


class TestJSONReportWriter(unittest.TestCase):
    """Unit tests for JSON report writing"""
    
    def setUp(self):
        """Set up test fixtures"""
        from sales_analysis_main import JSONReportWriter
        self.writer = JSONReportWriter()
        self.test_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json')
        self.test_file.close()
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_file.name):
            os.unlink(self.test_file.name)
    
    def test_write_valid_report(self):
        """Test writing valid report data"""
        test_data = {
            "analysis_type": "test",
            "results": {"total": 100, "average": 50}
        }
        
        self.writer.write_report(test_data, self.test_file.name)
        
        # Verify file was created and contains correct data
        self.assertTrue(os.path.exists(self.test_file.name))
        
        with open(self.test_file.name, 'r') as f:
            written_data = json.load(f)
        
        self.assertEqual(written_data["analysis_type"], "test")
        self.assertEqual(written_data["results"]["total"], 100)


class TestSampleDataGenerator(unittest.TestCase):
    """Unit tests for sample data generation"""
    
    def setUp(self):
        """Set up test fixtures"""
        from sales_analysis_main import SampleDataGenerator
        self.generator = SampleDataGenerator()
        self.test_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
        self.test_file.close()
    
    def tearDown(self):
        """Clean up test fixtures"""
        if os.path.exists(self.test_file.name):
            os.unlink(self.test_file.name)
    
    def test_generate_sample_data(self):
        """Test sample data generation"""
        num_records = 10
        self.generator.generate_sample_data(self.test_file.name, num_records)
        
        # Verify file was created
        self.assertTrue(os.path.exists(self.test_file.name))
        
        # Count records
        with open(self.test_file.name, 'r') as f:
            reader = csv.reader(f)
            rows = list(reader)
            # Header + data rows
            self.assertEqual(len(rows), num_records + 1)
    
    def test_generated_data_structure(self):
        """Test structure of generated data"""
        self.generator.generate_sample_data(self.test_file.name, 5)
        
        with open(self.test_file.name, 'r') as f:
            reader = csv.DictReader(f)
            first_row = next(reader)
            
            # Check all required fields are