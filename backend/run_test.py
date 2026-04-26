import subprocess
result = subprocess.run(
    ["python3", "-m", "pytest", "tests/test_assistant_views.py", "-v", "--tb=long"],
    capture_output=True,
    text=True,
    cwd=r"d:\HuaweiMoveData\Users\23038\Desktop\软件过程管理项目\SeatReservation\backend"
)
with open("test_output.txt", "w", encoding="utf-8") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
print("Test output saved to test_output.txt")