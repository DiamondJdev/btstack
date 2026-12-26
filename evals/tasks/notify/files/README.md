# jobs

Notification worker. A supervisor calls `run_once` in a loop and restarts the process on deploys.

Tests: `python3 -m unittest discover -s tests -t .`
