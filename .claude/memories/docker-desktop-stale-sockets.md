# Docker Desktop on the Windows PC: stale socket files

Docker Desktop failed to start with "rename …\*.sock …\*.sock.stale: The file cannot be accessed by the system". The cause: socket files left from a run that never shut down cleanly, in `%LOCALAPPDATA%\Docker\run` and `%LOCALAPPDATA%\docker-secrets-engine`. Deleting them (Docker quit first), then starting Docker Desktop, fixed it; a Windows restart releases them too.

**Why:** `backend/scripts/test-local.sh` needs Docker; without it the tests fall back to the Neon dev branch (about 30 minutes instead of 3). (2026-12-05, #299)

**How to apply:** If the script says Docker isn't running and Docker Desktop shows that error, ask Ernest to quit it and delete those files (the agent's permission rules block deleting them), or restart Windows. Never "Reset to factory defaults".
