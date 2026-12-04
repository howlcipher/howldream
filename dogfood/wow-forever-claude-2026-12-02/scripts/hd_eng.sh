#!/usr/bin/env bash
# Run the worktree HowlDream CLI with the sibling howl-provider-core (venv editable paths drifted; issues.md #6).
W=/run/host/run/media/system/tallgeese/dev/howldream-claude-eng
export PYTHONPATH=$W/src:/run/host/run/media/system/tallgeese/dev/howl-provider-core/src
export HOWL_FORBID_LOCAL_INFERENCE=1
exec /run/host/run/media/system/tallgeese/dev/howldream/.venv/bin/python -c 'import sys; from howldream.cli import main; sys.argv[0]="howldream"; raise SystemExit(main())' "$@"
