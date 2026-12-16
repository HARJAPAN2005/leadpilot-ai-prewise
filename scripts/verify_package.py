"""Check an exported submission ZIP, its media and its references locally."""

import json
from pathlib import Path
import re
import subprocess
import sys
import zipfile

archive = Path(sys.argv[1] if len(sys.argv) > 1 else "../LeadPilot-Submission.zip")
pages = {"00": 1, "01": 1, "02": 1, "03": 1, "04": 3, "05": 1, "07": 1, "08": 1}
root = Path("submission")
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    expected = {f.name for f in root.iterdir() if f.is_file()}
    assert expected == set(z.namelist()) and len(expected) == 13
    for name in expected:
        f = root / name
        data = z.read(name)
        if f.suffix in (".pdf", ".mp4"):
            assert f.read_bytes() == data
        else:
            assert (
                data.decode("utf8").splitlines()
                == f.read_text(encoding="utf8").splitlines()
            )
        if f.suffix == ".pdf":
            info = subprocess.check_output(["pdfinfo", str(f)]).decode(
                "utf8", errors="replace"
            )
            assert int(re.search(r"Pages:\s+(\d+)", info)[1]) == pages[name[:2]]
video = root / "06_DEMO_VIDEO.mp4"
meta = json.loads(
    subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)]
    )
)["streams"][0]
assert 180 <= float(meta["duration"]) <= 300 and meta["codec_name"] == "h264"
subprocess.run(
    ["ffmpeg", "-v", "error", "-xerror", "-i", str(video), "-f", "null", "-"],
    check=True,
)
print(
    "Verified 13 files, PDF pagination, video integrity and",
    meta["duration"],
    "seconds",
)
