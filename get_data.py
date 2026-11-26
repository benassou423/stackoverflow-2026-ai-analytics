"""Download the four survey files used by the app into data/.

Run once: uv run python get_data.py
The files already there are not downloaded again (about 260 MB in total for the first run).
"""
from logic import data

missing = data.missing_files()
if not missing:
    print(f"Already there: the {len(data.FILES)} files are in {data.DATA_DIR}")
else:
    print(f"Downloading {len(missing)} file(s) into {data.DATA_DIR}: {', '.join(missing)} ...")
    for name in data.download_data():
        print(f"Saved {name} ({(data.DATA_DIR / name).stat().st_size / 1e6:.1f} MB)")
