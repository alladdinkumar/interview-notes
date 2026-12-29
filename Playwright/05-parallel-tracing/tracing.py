import sys
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import expect

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from practice import shop  # noqa: E402


# @@ trace
def run_with_trace(context, file, test):
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    try:
        test()
    except Exception:
        context.tracing.stop(path=file)         # keep it only for a failure
        raise
    context.tracing.stop()
# @@ end


with shop("/products", logged_in=True) as page, tempfile.TemporaryDirectory() as folder:
    trace = Path(folder) / "trace.zip"
    run_with_trace(page.context, trace, lambda: expect(page.get_by_role("listitem")).to_have_count(4))
    assert not trace.exists()
    try:
        run_with_trace(page.context, trace, lambda: expect(page.get_by_role("listitem")).to_have_count(5, timeout=500))
        raise SystemExit("must fail")
    except AssertionError:
        names = zipfile.ZipFile(trace).namelist()
        assert any(n.endswith(".trace") for n in names)
        print("trace with", len(names), "files,", trace.stat().st_size // 1024, "KB")
