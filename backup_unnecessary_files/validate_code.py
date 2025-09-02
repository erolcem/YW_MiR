#!/usr/bin/env python3

"""
Code Validation and Quality Assurance Script

This script validates all the MiR control code for:
- Syntax errors
- Logic issues  
- Dependency problems
- Integration compatibility
"""

import ast
import sys
import os
import importlib.util
from typing import List, Dict, Tuple

class CodeValidator:
    """Validates Python code for syntax and basic logic issues"""
    
    def __init__(self):
        self.issues = []
        self.warnings = []
        
    def validate_file(self, file_path: str) -> Dict:
        """Validate a single Python file"""
        result = {
            "file": file_path,
            "syntax_valid": False,
            "imports_valid": False,
            "issues": [],
            "warnings": [],
            "suggestions": []
        }
        
        if not os.path.exists(file_path):
            result["issues"].append(f"File not found: {file_path}")
            return result
        
        try:
            with open(file_path, 'r') as f:
                content = f.read()
            
            # Check syntax
            try:
                ast.parse(content)
                result["syntax_valid"] = True
            except SyntaxError as e:
                result["issues"].append(f"Syntax error: {e}")
                return result
            
            # Check imports (basic check)
            result["imports_valid"] = self._check_imports(content, result)
            
            # Check for common issues
            self._check_logic_issues(content, result)
            
        except Exception as e:
            result["issues"].append(f"Validation error: {e}")
        
        return result
    
    def _check_imports(self, content: str, result: Dict) -> bool:
        """Check for import issues"""
        lines = content.split('\n')
        imports_valid = True
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            
            # Check for known problematic imports
            if 'import rospy' in line:
                result["warnings"].append(f"Line {i}: rospy import - requires ROS installation")
            elif 'from selenium' in line:
                result["warnings"].append(f"Line {i}: selenium import - requires selenium package")
            elif 'import requests' in line:
                # This is fine, it's a standard requirement
                pass
        
        return imports_valid
    
    def _check_logic_issues(self, content: str, result: Dict):
        """Check for common logic issues"""
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            line = line.strip()
            
            # Check for potential issues
            if 'except:' in line and 'except Exception' not in line:
                result["warnings"].append(f"Line {i}: Bare except clause - should catch specific exceptions")
            
            if '.get(' in line and 'get()' in line:
                result["warnings"].append(f"Line {i}: Empty .get() call - should provide default value")
            
            if 'time.sleep(' in line:
                # Extract sleep duration
                import re
                match = re.search(r'time\.sleep\((\d+(?:\.\d+)?)\)', line)
                if match:
                    duration = float(match.group(1))
                    if duration > 10:
                        result["suggestions"].append(f"Line {i}: Long sleep ({duration}s) - consider shorter intervals")
    
    def validate_integration(self) -> Dict:
        """Validate integration between files"""
        result = {
            "integration_valid": True,
            "issues": [],
            "suggestions": []
        }
        
        # Check if files can work together
        files_to_check = [
            "standalone_mir_control.py",
            "practical_integration.py", 
            "test_mir_api.py"
        ]
        
        for file_name in files_to_check:
            if not os.path.exists(file_name):
                result["issues"].append(f"Missing recommended file: {file_name}")
                result["integration_valid"] = False
        
        return result


def main():
    """Main validation function"""
    print("🔍 MiR100 Control Code Validation")
    print("=" * 50)
    
    validator = CodeValidator()
    
    # Files to validate
    files_to_validate = [
        "mir_api_control.py",
        "standalone_mir_control.py", 
        "practical_integration.py",
        "test_mir_api.py",
        "enhanced_web_mir_control.py",
        "collaborative_control.py",
        "example_integration.py"
    ]
    
    all_valid = True
    results = []
    
    # Validate each file
    for file_path in files_to_validate:
        print(f"\n📄 Validating {file_path}...")
        result = validator.validate_file(file_path)
        results.append(result)
        
        if result["syntax_valid"]:
            print("  ✅ Syntax: Valid")
        else:
            print("  ❌ Syntax: Invalid")
            all_valid = False
        
        if result["issues"]:
            print("  🚨 Issues:")
            for issue in result["issues"]:
                print(f"    - {issue}")
            all_valid = False
        
        if result["warnings"]:
            print("  ⚠️  Warnings:")
            for warning in result["warnings"]:
                print(f"    - {warning}")
        
        if result["suggestions"]:
            print("  💡 Suggestions:")
            for suggestion in result["suggestions"]:
                print(f"    - {suggestion}")
    
    # Integration validation
    print(f"\n🔗 Validating Integration...")
    integration = validator.validate_integration()
    
    if integration["integration_valid"]:
        print("  ✅ Integration: Valid")
    else:
        print("  ❌ Integration: Issues found")
        all_valid = False
    
    if integration["issues"]:
        print("  🚨 Integration Issues:")
        for issue in integration["issues"]:
            print(f"    - {issue}")
    
    # Summary
    print(f"\n📊 Validation Summary")
    print("=" * 30)
    
    syntax_valid_count = sum(1 for r in results if r["syntax_valid"])
    total_files = len(results)
    
    print(f"Files validated: {total_files}")
    print(f"Syntax valid: {syntax_valid_count}/{total_files}")
    print(f"Overall status: {'✅ PASS' if all_valid else '❌ ISSUES FOUND'}")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    print("1. Install dependencies: pip install requests")
    print("2. For web control: pip install selenium")
    print("3. Test connectivity: python test_mir_api.py <mir_ip>")
    print("4. Start with standalone_mir_control.py for basic API control")
    print("5. Use practical_integration.py for production deployments")
    
    # Dependency check
    print(f"\n📦 Dependency Status:")
    try:
        import requests
        print("  ✅ requests: Available")
    except ImportError:
        print("  ❌ requests: Missing (pip install requests)")
    
    try:
        import selenium
        print("  ✅ selenium: Available")
    except ImportError:
        print("  ⚠️  selenium: Missing (optional - pip install selenium)")
    
    try:
        import rospy
        print("  ✅ rospy: Available")
    except ImportError:
        print("  ⚠️  rospy: Missing (optional - for ROS integration)")
    
    return all_valid


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
