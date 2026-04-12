#!/usr/bin/env python3
"""Run all CI tests locally."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from tests.protocols import TestContext, execute_layer
from tests.test_structure import StructureTests
from tests.test_consistency import ConsistencyTests
from tests.test_drift import DriftTests
from tests.test_traceability import TraceabilityTests
from tests.test_quality import QualityTests


def main():
    context = TestContext(
        wiki_root="wiki",
        raw_root="raw",
        project_root=".",
        trigger="weekly"
    )
    
    layers = [
        StructureTests(),
        ConsistencyTests(),
        DriftTests(),
        TraceabilityTests(),
        QualityTests(),
    ]
    
    all_passed = True
    for layer in layers:
        print(f"\n=== {layer.name} ===")
        result = execute_layer(layer, context)
        
        print(f"Passed: {result.passed}")
        print(f"Duration: {result.duration_ms}ms")
        
        if result.errors:
            print("Errors:")
            for e in result.errors[:5]:
                print(f"  - {e}")
        
        if result.warnings:
            print("Warnings:")
            for w in result.warnings[:5]:
                print(f"  - {w}")
        
        if result.info:
            print("Info:")
            for i in result.info[:5]:
                print(f"  - {i}")
        
        all_passed = all_passed and result.passed
    
    print(f"\n=== Summary ===")
    print(f"All tests passed: {all_passed}")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())