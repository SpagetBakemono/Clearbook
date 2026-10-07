# Tests must never touch a real Clearbook data folder: point local mode at a
# throwaway one before the app is imported.
import os
import tempfile

os.environ.setdefault("CLEARBOOK_DATA_DIR", tempfile.mkdtemp(prefix="clearbook-test-"))
