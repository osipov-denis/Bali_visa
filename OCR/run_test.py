#!/usr/bin/env python
"""
OCR Auto-test Script
Tests all engines on files from tests/OCR_test
"""
import sys
import os
from pathlib import Path
from datetime import datetime
import json
import logging

# Fix Windows console
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except:
        pass

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import OCR module
from passport_ocr import extract_passport_data, save_result


def run_test(test_dir: str):
    """Run OCR tests on all files in directory"""
    test_path = Path(test_dir)
    
    if not test_path.exists():
        logger.error(f"Test directory not found: {test_dir}")
        return
    
    # Output directory
    output_path = test_path / "results"
    output_path.mkdir(exist_ok=True)
    
    # Find test files
    extensions = ['.pdf', '.jpg', '.jpeg', '.png']
    test_files = []
    for ext in extensions:
        test_files.extend(test_path.glob(f"*{ext}"))
    
    if not test_files:
        logger.error(f"No test files found in: {test_dir}")
        return
    
    print("=" * 70)
    print("OCR AUTO-TEST")
    print("=" * 70)
    print(f"Test directory: {test_dir}")
    print(f"Found {len(test_files)} test files")
    print("")
    
    all_results = {}
    all_reports = []
    
    for i, file_path in enumerate(test_files, 1):
        print("-" * 70)
        print(f"[{i}/{len(test_files)}] {file_path.name}")
        print("-" * 70)
        
        try:
            result = extract_passport_data(str(file_path))
            all_results[file_path.name] = result
            
            # Print summary
            print(f"\n  Passport: {result.final.passport_number or 'Not found'}")
            print(f"  Name: {result.final.full_name or 'Not found'}")
            print(f"  DOB: {result.final.date_of_birth or 'Not found'}")
            print(f"  Expiry: {result.final.expiry_date or 'Not found'}")
            print(f"  Nationality: {result.final.nationality or 'Not found'}")
            print(f"  Sex: {result.final.sex or 'Not found'}")
            print(f"  Confidence: {result.final.confidence:.1%}")
            print(f"  Agreement: {result.agreement_score:.1%}")
            print(f"  Best: {result.best_engine}")
            print(f"  Time: {result.total_processing_time:.2f}s")
            
            # Generate report
            report = result.to_report()
            all_reports.append(f"\n\nFile: {file_path.name}\n{report}")
            
            # Save individual result
            save_result(result, str(output_path / f"{file_path.stem}_result.json"))
            
        except Exception as e:
            logger.error(f"Error processing {file_path.name}: {e}")
            import traceback
            traceback.print_exc()
    
    # Save combined report
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = output_path / f"ocr_report_{timestamp}.txt"
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("OCR COMPARISON REPORT\n")
        f.write(f"Generated: {datetime.now().isoformat()}\n")
        f.write(f"Files: {len(test_files)}\n")
        f.write("\n".join(all_reports))
    
    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    print(f"Report: {report_file}")
    
    # Success rate
    success = sum(1 for r in all_results.values() if r.final.confidence > 0)
    print(f"Success: {success}/{len(test_files)} ({100*success/len(test_files):.0f}%)")


def test_single(file_path: str):
    """Test single file"""
    print(f"Testing: {file_path}")
    result = extract_passport_data(file_path)
    print(result.to_report())
    return result


if __name__ == "__main__":
    default_dir = str(Path(__file__).parent.parent / "tests" / "OCR_test")
    
    if len(sys.argv) > 1:
        path = sys.argv[1]
        if os.path.isfile(path):
            test_single(path)
        else:
            run_test(path)
    elif Path(default_dir).exists():
        run_test(default_dir)
    else:
        print(f"Usage: python {sys.argv[0]} [directory|file]")
        print(f"Default: {default_dir}")
