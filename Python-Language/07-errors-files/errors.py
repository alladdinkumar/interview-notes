import json
import logging
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

log = logging.getLogger(__name__)


# @@ full
class ConfigError(Exception):
    """The settings file cannot be used."""


def load_settings(path):
    try:
        text = Path(path).read_text(encoding="utf-8")
    except FileNotFoundError:
        return {}                               # allowed: use the defaults
    else:                                       # only when nothing was raised
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            raise ConfigError(f"{path}, line {e.lineno}: {e.msg}") from e    # keeps the cause
    finally:
        log.debug("looked at %s", path)         # always


# @@ context
class Timer:
    def __enter__(self):
        self.start = time.perf_counter()
        return self

    def __exit__(self, kind, error, traceback):
        self.seconds = time.perf_counter() - self.start
        return False                            # do not swallow the exception


@contextmanager
def changed(settings, **new):
    old = settings.copy()
    settings.update(new)
    try:
        yield settings
    finally:                                    # also after an error in the block
        settings.clear()
        settings.update(old)


# @@ files
def save_atomically(path, data):
    """Readers see the old file or the new one, never half of it."""
    path = Path(path)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    part.replace(path)


# @@ process
def python_version():
    result = subprocess.run([sys.executable, "--version"],      # a list, no shell
                            capture_output=True, text=True, timeout=30, check=True)
    return result.stdout.strip()
# @@ end


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "settings.json"
        assert load_settings(file) == {}
        save_atomically(file, {"name": "Āsha", "retries": 3})
        assert load_settings(file) == {"name": "Āsha", "retries": 3} and [p.name for p in Path(folder).iterdir()] == ["settings.json"]
        file.write_text('{"a": 1,\n b}', encoding="utf-8")
        try:
            load_settings(file)
            raise SystemExit("must fail")
        except ConfigError as e:
            assert "line 2" in str(e) and isinstance(e.__cause__, json.JSONDecodeError)
    s = {"url": "test"}
    try:
        with changed(s, url="staging", extra=1):
            assert s == {"url": "staging", "extra": 1}
            raise RuntimeError
    except RuntimeError:
        assert s == {"url": "test"}
    with Timer() as t:
        time.sleep(0.02)
    assert 0.01 < t.seconds < 5
    assert python_version().startswith("Python 3.")
