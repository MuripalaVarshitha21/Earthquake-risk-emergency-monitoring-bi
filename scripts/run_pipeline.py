import subprocess
import sys
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
LOG_FOLDER = PROJECT_ROOT / "logs"

LOG_FOLDER.mkdir(parents=True, exist_ok=True)

SCRIPTS = [
    PROJECT_ROOT / "scripts" / "extract_earthquakes.py",
    PROJECT_ROOT / "scripts" / "clean_earthquakes.py",
    PROJECT_ROOT / "scripts" / "load_to_postgresql.py",
]


def run_script(script_path):
    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    output = result.stdout

    if result.stderr:
        output += "\nERROR OUTPUT:\n" + result.stderr

    if result.returncode != 0:
        raise RuntimeError(
            f"{script_path.name} failed.\n{output}"
        )

    return output


def run_pipeline():
    start_time = datetime.now()
    status = "FAILED"

    log_lines = [
        "Earthquake Risk and Emergency Monitoring ETL",
        f"Started: {start_time}",
        "=" * 60,
    ]

    try:
        print("Starting earthquake ETL pipeline...")

        for script in SCRIPTS:
            message = f"\nRunning {script.name}..."
            print(message)
            log_lines.append(message)

            output = run_script(script)
            print(output)
            log_lines.append(output)

        status = "SUCCESS"

        print(
            "\nFull ETL pipeline completed successfully."
        )

    except Exception as error:
        print(f"\nPipeline failed: {error}")
        log_lines.append(str(error))
        raise

    finally:
        finish_time = datetime.now()

        log_lines.extend(
            [
                "=" * 60,
                f"Status: {status}",
                f"Finished: {finish_time}",
                f"Duration: {finish_time - start_time}",
            ]
        )

        log_file = (
            LOG_FOLDER
            / f"pipeline_{start_time:%Y%m%d_%H%M%S}.log"
        )

        log_file.write_text(
            "\n".join(log_lines),
            encoding="utf-8",
        )

        print(f"Log saved to: {log_file}")


if __name__ == "__main__":
    run_pipeline()