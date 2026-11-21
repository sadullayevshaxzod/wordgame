"""Runtime initialization: volumes are mounted here, unlike Railway pre-deploy."""
import os
import sys
import subprocess
from pathlib import Path

def main():
    os.chdir(Path(__file__).resolve().parent)
    if os.environ.get('SEED_CATALOG', 'False').lower() == 'true':
        subprocess.run([sys.executable, 'manage.py', 'seed_catalog'], check=True)
    port = int(os.environ.get('PORT', '8000'))
    if not 1 <= port <= 65535:
        raise ValueError('PORT noto‘g‘ri.')
    # [::] accepts Railway IPv6 private networking and dual-stack public health checks.
    args = [sys.executable, '-m', 'gunicorn', 'config.wsgi:application',
            '--bind', f'[::]:{port}', '--workers', '2', '--threads', '2',
            '--timeout', '45', '--forwarded-allow-ips', '', '--error-logfile', '-']
    os.execv(sys.executable, args)

if __name__ == '__main__':
    main()
