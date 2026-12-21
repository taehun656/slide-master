"""Open the shared Confirm UI in a new, local gallery project."""
from pathlib import Path
import subprocess
import sys
import tempfile

if __name__ == '__main__':
    scripts = Path(__file__).resolve().parent
    projects = scripts.parents[3] / 'projects'
    projects.mkdir(exist_ok=True)
    project = Path(tempfile.mkdtemp(prefix='gallery-', dir=projects))
    confirmation = project / 'confirm_ui'
    confirmation.mkdir()
    (confirmation / 'recommendations.json').write_text(
        '{"gallery":true,"lang":"ko","recommend":{"template":"free","canvas":"ppt169"}}\n',
        encoding='utf-8')
    print('Selection:', confirmation / 'result.json', flush=True)
    sys.exit(subprocess.call([sys.executable, str(scripts / 'confirm_ui/server.py'),
                              str(project), *sys.argv[1:]]))
