Master Prompt — OmniFair AI Project

Purpose
- Prepare an autonomous agent or developer ("worker") to fully understand, set up, verify, and tidy this repository so the system can run end-to-end locally and with Supabase.

High-level objectives
1. Understand repo structure and architecture (FastAPI backend, Supabase Postgres, Next.js frontend, ML assets).
2. Ensure environment is configured and secrets are handled securely (do NOT commit secrets).
3. Run database schema creation (use safe chunked SQL files included).
4. Run test suite and fix any failing issues.
5. Start backend and frontend and verify the web app login flow.
6. Tidy workspace by moving non-essential or large files into `cleanup_backup/`.
7. Produce a short status report with commands run, test output, and any open issues.

Assumptions
- The worker has access to this repository on local disk (path: d:\laurence project folder).
- The worker will not connect to remote services using credentials pasted into chat. If remote DB access is required, the operator will run commands or provide secure ephemeral credentials out-of-band.
- Python 3.11+ (3.12 recommended), Node.js installed for frontend, and `psql` CLI available for direct DB operations. Git available for commits.

What to inspect first
- Read `app/` to understand the FastAPI backend and `app/services/auth_service.py` for Supabase auth integration.
- Open `supabase_schema_chunk_01_types.sql`..`_04_triggers_functions.sql` to understand DB schema and the run order.
- Check `test_database_login.py` for how tests validate Supabase connectivity and auth.

Step-by-step tasks
1. Setup local environment
   - Create and activate a virtual environment.
     - Windows (PowerShell):
       ```powershell
       python -m venv .venv
       .venv\Scripts\Activate.ps1
       pip install -r requirements.txt
       pip install -r requirements-supabase.txt
       ```
   - Install Node dependencies for frontend:
       ```bash
       cd frontend
       npm install
       ```

2. Database schema (recommended: use chunked SQL files)
   - Run chunks in order using Supabase SQL Editor or local `psql`:
     - `supabase_schema_chunk_01_types.sql`
     - `supabase_schema_chunk_02_core_tables.sql`
     - `supabase_schema_chunk_03_relations_indexes.sql`
     - `supabase_schema_chunk_04_triggers_functions.sql`
   - Verify with:
     ```sql
     SELECT table_schema, table_name FROM information_schema.tables WHERE table_schema='public' ORDER BY table_name;
     ```

3. Run tests
   - From project root:
     ```powershell
     python test_database_login.py
     ```
   - Expect: 4/4 tests passing once schema and credentials are correct.

4. Start services and smoke test
   - Backend:
     ```powershell
     python -m uvicorn app.main:app --reload --port 8000
     ```
   - Frontend (in new terminal):
     ```bash
     cd frontend
     npm run dev
     ```
   - Visit http://localhost:3000 and log in with the seeded admin user if present (admin@omnifair.com / admin123). If not seeded, create a user via API or Supabase.

5. Triage common failures
   - If tests fail due to missing tables: re-run chunked SQL and check job output in Supabase (History → Jobs).
   - If bcrypt or password hashing issues: ensure `bcrypt` installed and matches version constraints in `requirements.txt`.
   - If Supabase connection raises "Could not find the table 'public.user'": schema not applied or wrong project URL/keys.

6. Tidy workspace (safe approach)
   - Do NOT permanently delete files without confirmation. Move candidates to `cleanup_backup/`.
   - Candidate items (suggested):
     - Large runtime artifacts: `dump.rdb`, `celerybeat-schedule*`, `ml_logs/`, `ml_models/`, `temp_packages/`
     - Local setup artifacts: `setup_complete.bat`, `start_omnifair_local.bat`, `start-omnifair.bat`, multiple redundant README_* or status files if duplicates.
   - Use the included `cleanup_move_unwanted.ps1` script to interactively pick which to move.

7. Commit and branch workflow
   - Create a feature branch for changes: `git checkout -b tidy/schema-run-<date>`
   - Commit incremental changes with descriptive messages.

Deliverables
- A short `STATUS.md` summarizing:
  - Commands executed
  - Test outputs
  - Tables created
  - Any failing tests and proposed fixes
- Optional: a PR from branch `split-schema-chunks` if pushed to remote.

Security and cleanup
- Rotate any API keys or DB passwords accidentally pasted publicly.
- Never commit `.env` files or secrets.

If you are an automated worker (agent) executing these steps, log every command, capture outputs, and stop if credentials are required — request secure input from the operator. If you are a human developer, follow the steps above and paste outputs or error logs for the operator to review.