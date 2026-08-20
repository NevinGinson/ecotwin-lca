"""
Run ONE Streamlit page through Streamlit's AppTest harness and report the result.

Used by tests/test_app_pages.py, which spawns this as a subprocess per page.

Why a subprocess: running many AppTest scripts inside a single pytest process makes
pyarrow's pandas->arrow conversion segfault in this environment (a pyarrow/numpy
threading issue, not an app bug - each page passes on its own). One process per page
keeps the test honest and reliable.

Usage:  python scripts/run_page_check.py <page_path> [json_session_state]
Exit 0 = the page ran with no exception.
"""
from __future__ import annotations

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from streamlit.testing.v1 import AppTest  # noqa: E402


def main() -> int:
    page = sys.argv[1]
    state = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}

    at = AppTest.from_file(os.path.join(ROOT, page), default_timeout=240)
    for k, v in state.items():
        at.session_state[k] = v
    at.run()

    if at.exception:
        for e in at.exception:
            print(f"EXCEPTION: {e.value}", file=sys.stderr)
        return 1

    # dump a little of what the page rendered, so the caller can assert on it
    payload = {
        "metrics": [f"{m.label}: {m.value}" for m in at.metric],
        "markdown": [str(m.value) for m in at.markdown],
        "errors": [str(e.value) for e in at.error],
        "warnings": [str(w.value) for w in at.warning],
        "n_charts": len(at.get("plotly_chart")),
        "n_dataframes": len(at.get("arrow_data_frame")),
    }
    print("---PAYLOAD---")
    print(json.dumps(payload))
    return 0


if __name__ == "__main__":
    sys.exit(main())
