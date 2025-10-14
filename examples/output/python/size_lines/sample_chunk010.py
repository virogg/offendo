def main():
    """Main function."""
    processor = DataProcessor("test")
    processor.add_data(10)
    processor.add_data(20)
    processor.add_data(30)

    results = processor.process()
    print(f"Results: {results}")

    generator = ReportGenerator()
    report = generator.generate(results)
    print(f"Report: {report}")