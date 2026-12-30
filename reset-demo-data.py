"""Reset local sample records. Stop Django before running."""
from pathlib import Path
import shutil
base=Path(__file__).resolve().parent
source=base/'database'/'pristine-demo.sqlite3'
dest=base/'database'/'demo.sqlite3'
shutil.copyfile(source,dest)
print('DETARA demo SQLite database restored from pristine sample. No live data touched.')
