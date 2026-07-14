import subprocess
# import sys
#
# # Use platform-appropriate command
# if sys.platform == "win32":
#     # Windows command
#     result = subprocess.run(["cmd", "/c", "dir"], capture_output=True, text=True)
# else:
#     # Unix/Linux/Mac command
#     result = subprocess.run(["ls", "-la"], capture_output=True, text=True)
#
# print("Return code:", result.returncode)   # 0 = success
# print("Output:\n", result.stdout)
# print("Errors:\n", result.stderr)


# 1. Just run a command and check if it succeeded (Windows)
subprocess.run("mkdir new_folder1", shell=True, check=True)
print("[OK] Created new_folder1")

# 2. Capture output and use it in your code (Windows)
result = subprocess.run("echo Hello World", shell=True, capture_output=True, text=True)
message = result.stdout.strip()
print(f"[OK] Captured message: '{message}'")

# 3. Pass input to a command (like piping) - Windows: findstr instead of grep
result = subprocess.run("findstr error", shell=True, input="info log\nerror found\n",
                        capture_output=True, text=True)
print(f"[OK] Filtered output: {result.stdout.strip()}")

# 4. Run a shell pipeline (using shell=True) - Windows: dir instead of ls
result = subprocess.run("dir *.py /b", shell=True, capture_output=True, text=True)
print(f"[OK] Python files found:\n{result.stdout}")

# 5. Handle errors gracefully - Windows: type instead of cat
try:
    subprocess.run("type nonexistent.txt", shell=True, check=True, capture_output=True)
except subprocess.CalledProcessError as e:
    print(f"[OK] Error handling works! Command failed with code {e.returncode}")