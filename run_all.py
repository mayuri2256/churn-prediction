"""Run the whole pipeline end to end:  python run_all.py"""
import subprocess, sys, pathlib

root = pathlib.Path(__file__).resolve().parent
steps = ["src/generate_data.py", "src/train.py", "src/prepare_powerbi.py", "src/build_dashboard.py"]
for s in steps:
    print(f"\n=== Running {s} ===")
    subprocess.run([sys.executable, str(root / s)], check=True, cwd=root)
print("\nAll steps finished. Start the app with:  streamlit run app.py")
