I’ll run this as a presentation-readiness audit: first map the runnable entry points and test surface, then exercise the backend, frontend, and Linux captive-portal/network pieces without modifying files. I’ll report only observed issues, severity, reproduction evidence, and recommended fixes.

Created 5 todos

Read 

Read 

Read 

Read 

Read 

Read memory

The first pass shows a split architecture: the root docs describe `network` as the backend, while the root also contains a second `app` implementation and the root Docker image exposes only port 8000. I’m checking which copy is actually runnable, how the frontend chooses its API, and whether the captive-portal files are wired into startup or are currently documentation-only.

Read 

Read 

Read 

Read 

Read 

Read 

Read 

Read 

The controlling runtime is the root `app.main:app`, not `main.py`; the setup script launches the root app after changing to the repository parent. A cheap discriminator is to run the documented test suite and import the root app, then probe its route behavior; that will expose whether the presentation path is internally consistent before I inspect deeper security and portal defects.

Starting: *Run existing tests and static checks* (2/5)

Ran terminal command:  python -m pytest -q
Completed with input:  python -m pytest -q

Ran terminal command: from app.main import app; print(app.title); print('\n'.join(sorted(f'{r.path} {sorted(r.methods or [])}' for r in app.routes)))
Completed with input: from app.main import app; print(app.title); print('\n'.join(sorted(f'{r.path} {sorted(r.methods or [])}' for r in app.routes)))

Ran terminal command:  npm run build
Completed with input:  npm run build

Ran terminal command:  rg -n "ADMIN_KEY|X-Admin-Key|allow_origins|submissions|fetch\(|/api/v1|redirect|portal|dnsmasq|hostapd|TODO|pass$|except Exception" app network frontend tests docs README.md
Completed with input:  rg -n "ADMIN_KEY|X-Admin-Key|allow_origins|submissions|fetch\(|/api/v1|redirect|portal|dnsmasq|hostapd|TODO|pass$|except Exception" app network frontend tests docs README.md

The baseline already surfaced three concrete presentation blockers: the documented frontend build command was run from the repository root and has no `package.json`, the expected `rg` audit tool is unavailable in this shell, and the route-enumeration probe itself needs to account for mounted routers. I’m narrowing the next checks to the actual `frontend` directory, the test output, and the authentication/file-serving implementations.

Read 

Read 

Read 

Read 

Read 

Read 

Read 

Ran terminal command:  cd frontend && npm run build

Ran terminal command:  python -m pytest tests -q
Completed with input:  python -m pytest tests -q

Read 

Read 

Read 

Read 

Read 

Read 

The maintained frontend build succeeds when run from `frontend`, but the root test command was contaminated by the terminal’s persistent directory after that build, so I’m rerunning it from an explicit repository path. The code review also reveals a likely high-impact gap: the Linux script starts only FastAPI, while DNS redirects clients to `192.168.4.1` and no root/portal route is defined; I’ll verify that behavior directly and test unauthenticated submission/admin access.

Ran terminal command:  cd /c/Users/user/ripple && python -m pytest tests -q

Ran terminal command:  cd /c/Users/user/ripple && python -m compileall -q app intelligence shared scripts

Ran terminal command: from app.main import app; print('title:', app.title); print('root:', [getattr(r, 'path', None) for r in app.routes if getattr(r, 'path', None) == '/']); print('health:', [getattr(r, 'path', None) for r in app.routes if 'health' in getattr(r, 'path', '')])

Ran terminal command: from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); checks=[('root', c.get('/')),('api_health', c.get('/api/v1/health')),('admin_no_key', c.get('/api/v1/admin/stats')),('submissions_no_auth', c.get('/api/v1/submissions')),('options', c.options('/api/v1/files', headers={'Origin':'http://localhost:5173','Access-Control-Request-Method':'GET'}))]; [(print(name, r.status_code, r.headers.get('location'), r.headers.get('access-control-allow-origin'), r.text[:180])) for name,r in checks]

Read 

Read , lines 1 to 320

The backend tests pass (`10 passed`), but they do not cover the live persona path, which fails because it assumes a server is already running. Direct probes confirm the root URL returns `404`, the student submissions endpoint exposes every stored submission without authentication, and the frontend’s configured admin key (`change-me-before-deployment`) does not match the backend default (`change_me`). I’m now checking exploitability and workflow defects such as upload limits, filename handling, admin UI behavior, and whether the portal can actually serve the built frontend.

Read 

Read 

Read 

Read 

Read 

Read 

Read 

Read 

The core test suite is green, but its coverage is misleading: it validates the in-process app with an existing local database and does not test deployment, authorization, file-size limits, or captive-portal navigation. I’ve confirmed two user-visible blockers and one privacy defect; I’m doing a final focused pass over deployment consistency, SSRF/upload abuse, and the Linux script’s operational assumptions before ranking the findings.

Starting: *Exercise API and frontend workflows* (3/5)

Ran terminal command: from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); headers_list=[('default', {'X-Admin-Key':'change_me'}),('frontend', {'X-Admin-Key':'change-me-before-deployment'}),('wrong', {'X-Admin-Key':'wrong'})]; [(print(name, c.get('/api/v1/admin/stats', headers=headers).status_code)) for name,headers in headers_list]

Ran terminal command: from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); r=c.post('/api/v1/submissions', data={'student_identifier':'qa','course_code':'CSM352'}, files={'file':('x.pdf',b'qa','application/pdf')}); print('upload',r.status_code,r.text[:300]); r=c.get('/api/v1/submissions'); print('list',r.status_code,'count',r.json().get('total'),'fields',list(r.json().get('submissions',[{}])[0].keys()) if r.json().get('submissions') else [])

Ran terminal command:  cd /c/Users/user/ripple && bash -n network/setup_portal.sh && (command -v shellcheck >/dev/null && shellcheck network/setup_portal.sh || true) && git status --short

Ran terminal command:  cd /c/Users/user/ripple && docker compose config

Ran terminal command: from app.main import app; from fastapi.routing import APIRoute; print('\n'.join(f'{r.path} {sorted(r.methods)}' for r in app.routes if isinstance(r, APIRoute)))

Read 

Read 

Ran terminal command: from pathlib import Path; p=Path('.env'); print('env keys:', ', '.join(line.split('=',1)[0] for line in p.read_text().splitlines() if line.strip() and not line.lstrip().startswith('#') and '=' in line) if p.exists() else 'missing')

Ran terminal command:  cd /c/Users/user/ripple && docker compose build
Completed with input:  cd /c/Users/user/ripple && docker compose build

Checked workspace, no problems found

Read 

Read 

Read 

Read 

The final checks show the Docker image cannot be tested here because Docker Desktop’s Linux engine is unavailable, while the shell syntax is valid. More importantly, the unified app exposes only `/health` as a non-router root endpoint and does not serve `dist`; the README/walkthrough therefore describe a portal flow that the shipped startup command cannot provide. I’m checking duplicate intelligence routes and the AI endpoint once, then I’ll close with a severity-ordered report and no code changes.

Read 

Read 

Read 

Read 

Read 

Read 

Read 

Read 

The duplicate router registration is a serious security finding: intelligence routes are registered before the protected network routes, so `/crawler/sources` and `/prefetch/queue` resolve to public implementations, and the intelligence recommendation route overrides the validated network version. I’m verifying those exact route responses and collecting precise file locations for the final report; I will leave all source and configuration files untouched.

Ran terminal command: from fastapi.testclient import TestClient; from app.main import app; c=TestClient(app); paths=['/api/v1/crawler/sources','/api/v1/prefetch/queue','/api/v1/files/1/recommendations?limit=1000']; [(print(p, c.get(p).status_code, c.get(p).text[:160])) for p in paths]

Ran terminal command: import json; from app.main import app; paths=app.openapi()['paths']; print('\n'.join(sorted(paths)))

Ran terminal command: from pathlib import Path; targets={'app/main.py':['allow_origins','include_router','@app.get'], 'app/routes/submissions.py':['@router.post','@router.get','student_identifier','UploadFile'], 'app/routers/crawler.py':['@router.get','@router.post','x_admin_key'], 'app/routers/prefetch.py':['@router.get'], 'app/routers/recommendations.py':['@router.get'], 'network/setup_portal.sh':['iptables','dnsmasq','hostapd','uvicorn','cd ..'], 'frontend/src/config.js':['USE_MOCK','API_BASE_URL','ADMIN_KEY']}; [(print(f'[{f}]') or [print(i+1,line) for i,line in enumerate(Path(f).read_text().splitlines()) if any(x in line for x in keys)]) for f,keys in targets.items()]

Ran terminal command:  cd /c/Users/user/ripple && git diff --stat && git status --short | sed -n '1,80p'

The route probes confirm the unauthenticated exposure: crawler sources and prefetch queue return `200`, and recommendations accept `limit=1000` through the intelligence implementation with a different response shape than the frontend contract. That likely breaks the file-detail recommendations UI, so I’m validating the consumer’s expected fields and then I’ll finalize the audit with the passing checks and residual test gaps.

Read 

Read 

Read 

Read 

Read 

Read 

Completed: *Exercise API and frontend workflows* (3/5)

## Critical Findings

1. **Captive portal does not actually serve the frontend**
   - `GET http://192.168.4.1/` returns `404`.
   - FastAPI does not mount `dist`.
   - `setup_portal.sh` starts only Uvicorn; it never builds or serves the React app.
   - Recommendation: serve the built frontend from FastAPI or run a production web server on port 80, with SPA fallback to `index.html`.
   - Evidence: `main.py:80`, `setup_portal.sh:42-44`

2. **Captive portal auto-login behavior is incomplete**
   - Wildcard DNS redirects domains, but there are no captive-network detection routes such as `/generate_204`, `/hotspot-detect.html`, or `/connecttest.txt`.
   - HTTPS captive checks cannot be transparently redirected by the current HTTP iptables rule.
   - Recommendation: implement standard detection endpoints and document that HTTPS interception is unsupported or use a proper captive portal solution.
   - Evidence: `dnsmasq.conf`, `setup_portal.sh:28-31`

3. **Student submissions are publicly readable**
   - `GET /api/v1/submissions` returns all students’ submissions without authentication.
   - The response includes student IDs, filenames, hashes, timestamps, and server filesystem paths.
   - `POST /api/v1/submissions/sync` is also unauthenticated.
   - Recommendation: restrict list/history to an authenticated student identity or signed receipt token, protect admin-wide listings and sync operations, and never return `local_path`.
   - Evidence: `submissions.py:90`, `schemas.py`

4. **Admin protection is client-side and the secret is shipped to every browser**
   - The admin key is embedded in frontend source and can be recovered from the JavaScript bundle.
   - The React session gate is not security; anyone can call the API directly.
   - Recommendation: use real server-side authentication, rotate the exposed key, and remove the shared secret from frontend configuration.
   - Evidence: `config.js:18-21`, `AdminLayout.jsx`

## High-Priority Findings

5. **Protected routes are bypassed by duplicate router registration**
   - Intelligence routers are registered before protected network routers.
   - `/crawler/sources` and `/prefetch/queue` return `200` without an admin key.
   - `/crawler/run` accepts an optional key but never validates it.
   - Recommendation: remove duplicate endpoints or apply one shared authentication dependency to the effective routes.
   - Evidence: `main.py:69-78`, `crawler.py:15`, `prefetch.py:9`

6. **Admin URL fetching is an SSRF risk**
   - `/admin/fetch` allows the server to request arbitrary URLs.
   - A compromised admin credential could access localhost, cloud metadata endpoints, private network services, or internal files exposed over HTTP.
   - Recommendation: allow only approved HTTPS hosts, resolve DNS safely, reject private/link-local/loopback IPs, and enforce response size/type limits.
   - Evidence: `cache_engine.py`, `admin.py`

7. **Uploads have no size, type, or quota limits**
   - Any network user can upload arbitrarily large files.
   - This enables disk exhaustion and denial of service.
   - Recommendation: enforce request and per-file limits, validate MIME/signatures, use quotas, and reject unsafe filenames.

8. **The documented end-to-end test is not self-contained**
   - `python -m pytest -q` produced `10 passed, 1 failed`.
   - The failure is `test_persona.py`, which assumes a server is already running on port 8000.
   - Recommendation: convert it into a TestClient/in-process test or explicitly start the server as a fixture.
   - Evidence: `test_persona.py`

## Medium-Priority Findings

9. **Documentation commands are inconsistent**
   - Root README says `cd shared && psql -f db_schema.sql`, but the schema is under `docs`.
   - The root Docker setup does not serve the frontend.
   - The frontend README and network walkthrough describe different deployment responsibilities.
   - Evidence: `README.md`, `db_schema.sql`, `README.md`

10. **Health reporting is overly optimistic**
   - `scheduler_ok` is hardcoded to `True`.
   - A healthy API response does not prove hostapd, dnsmasq, iptables, frontend serving, or background jobs are working.
   - Recommendation: perform real scheduler and service checks and expose them separately.

## What Worked

- Maintained backend tests: **10 passed**.
- Python compilation checks passed.
- Frontend production build passed from `frontend`.
- File browsing, health, AI fallback, caching, downloads, and submission hashing have working basic paths.
- `setup_portal.sh` passes Bash syntax validation.
- Docker Compose configuration renders correctly, although Docker itself was unavailable.

The audit did not modify source code. The live probes did create test data in the local database, including a QA submission and crawler-source records; remove those demo records before presentation.