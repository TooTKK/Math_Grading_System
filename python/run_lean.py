import subprocess
import os
import tempfile
from typing import Tuple


def run_lean(lean_code: str, file_name: str = "temp.lean") -> Tuple[str, str, int]:
    """
    Execute Lean code and return stdout, stderr, and return code.
    
    Args:
        lean_code: Lean source code as string
        file_name: Name of the temporary Lean file
    
    Returns:
        (stdout, stderr, return_code) tuple
    """
    try:
        # Create temporary directory and file
        with tempfile.TemporaryDirectory() as temp_dir:
            lean_file_path = os.path.join(temp_dir, file_name)
            
            # Write Lean code to temporary file
            with open(lean_file_path, 'w', encoding='utf-8') as f:
                f.write(lean_code)
            
            # Execute Lean
            result = subprocess.run(
                ["lean", lean_file_path],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return result.stdout, result.stderr, result.returncode
    
    except subprocess.TimeoutExpired:
        return "", "Error: Lean execution timed out (exceeded 10 seconds)", -1
    except FileNotFoundError:
        return "", "Error: Lean is not installed. Please install Lean using 'elan'", -1
    except Exception as e:
        return "", f"Error: {str(e)}", -1


def save_lean_file(lean_code: str, output_path: str) -> bool:
    """
    Save Lean code to a file.
    
    Args:
        lean_code: Lean source code
        output_path: Path to save the file
    
    Returns:
        True if successful, False otherwise
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(lean_code)
        return True
    except Exception as e:
        print(f"Error saving Lean file: {str(e)}")
        return False

if __name__ == "__main__":
    # Test code
    test_code = """
def hello : String := "hello"

#eval hello
"""
    
    stdout, stderr, code = run_lean(test_code)
    print("=== STDOUT ===")
    print(stdout)
    print("\n=== STDERR ===")
    print(stderr)
    print(f"\n=== Return Code ===")
    print(code)
