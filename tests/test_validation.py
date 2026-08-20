"""The validation harness must pass. If the model stops being defensible, this fails."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_model_validation_has_no_failures():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "validate_model.py")],
                       capture_output=True, text=True, timeout=600, cwd=ROOT)
    assert p.returncode == 0, f"validation failed:\n{p.stdout[-3000:]}"
    assert "0 failed" in p.stdout


def test_validation_does_not_hide_its_warnings():
    """A validator that reports no warnings is not being honest about this model."""
    p = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "validate_model.py")],
                       capture_output=True, text=True, timeout=600, cwd=ROOT)
    assert "[warn]" in p.stdout, "the known weaknesses must still be surfaced"
