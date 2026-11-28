"""Run Cargo tests and verify the shared executable cursor decision."""

import os
import subprocess
import sys

commands = [
    [
        sys.executable,
        "-m",
        "intentbond.cargo_junit",
        "--bindings",
        "src/lib.rs",
        "--report",
        "tests.xml",
    ],
    [
        sys.executable,
        "-m",
        "intentbond.verus_junit",
        "--source",
        "src/cursor.rs",
        "--report",
        "proofs.xml",
        "--verus",
        os.environ.get("VERUS", "verus"),
        "--",
        "--edition=2024",
        "--crate-type=lib",
        "--crate-name=cursor",
        "--no-cheating",
        "--output-json",
        "--time-expanded",
    ],
]
results = [subprocess.run(command).returncode for command in commands]
sys.exit(int(any(results)))
