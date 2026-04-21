import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_assistant_views.py::TestDeepSeekAssistantIntentExtraction", "-v", "--tb=long"],
    capture_output=True,
    text=True,
    cwd=r"d:\HuaweiMoveData\Users\23038\Desktop\软件过程管理项目\SeatReservation\backend",
    timeout=60
)

with open(r"d:\HuaweiMoveData\Users\23038\Desktop\软件过程管理项目\SeatReservation\backend\test_failure.txt", "w", encoding="utf-8") as f:
    f.write("STDOUT:\n")
    f.write(result.stdout)
    f.write("\n\nSTDERR:\n")
    f.write(result.stderr)
    f.write("\n\nRETURN CODE:\n")
    f.write(str(result.returncode))

print(f"Return code: {result.returncode}")
print("Test failure details saved")