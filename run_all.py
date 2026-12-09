"""Run the whole project:  python run_all.py"""
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
for step in ["01_generate_sample_data.py", "02_build_database_and_analyze.py", "03_excel_report_and_preview.py"]:
    print(f"\n>>> Running {step}")
    runpy.run_path(str(HERE / "scripts" / step), run_name="__main__")
print("\nDone. See the 'output' folder, then follow powerbi/BUILD_STEPS.md.")
