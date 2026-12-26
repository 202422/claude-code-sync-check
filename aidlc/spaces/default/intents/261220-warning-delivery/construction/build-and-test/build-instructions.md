# Build instructions

## Setup

Use Linux or WSL Bash, Python 3.9+ and Git (tested with 2.43). Run from the checkout root. The Python standard library suffices. No installed hook, network service or persistent configuration is needed.

## Build and verification

Compile in memory, run the suite from ../code-generation/unit-test-instructions.md and verify the six disposable Git cases.

```bash
python3 -B -c "from pathlib import Path; files = [*Path('core').glob('*.py'), *Path('adapters/claude-code').glob('*.py'), Path('tests/test_sync.py')]; [compile(p.read_bytes(), str(p), 'exec') for p in files]; print('Compiled', len(files), 'files')"
python3 -B -m unittest discover -s tests -p 'test_sync.py' -v
python3 -B adapters/claude-code/live_trial.py --smoke
```

Expect five files, all tests green, then three warnings and three silent checks. Each command must exit zero.

## Troubleshooting

Check python3 and git on PATH, writable tests and aidlc/.aidlc-engine directories, and local file transport support. The slow trial intentionally takes about five seconds.
