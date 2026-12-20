import subprocess

def execute_in_sandbox(target_module: str, test_file: str, timeout_sec: int = 5) -> dict:
    cmd = [
        "pytest",
        test_file,
        f"--cov={target_module}",
        "--cov-branch",
        "--tb=short",
        "-v"
    ]
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout_sec
        )
        return {
            "passed": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timed_out": False
        }
    except subprocess.TimeoutExpired as e:
        return {
            "passed": False,
            "returncode": -1,
            "stdout": e.stdout.decode() if e.stdout else "",
            "stderr": f"TimeoutError: Execution exceeded {timeout_sec}s (infinite loop detected).",
            "timed_out": True
        }

if __name__ == "__main__":
    res = execute_in_sandbox("sample_target", "test_sample_target.py")
    print("PASSED:", res["passed"], "| CODE:", res["returncode"])
    print(res["stdout"])