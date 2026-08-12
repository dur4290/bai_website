# BAI Site

BAI 진행 공유 웹앱입니다.

## React/Next app

The live `https://bai.haiinu.com` UI is the React/Next app in `apps/web`.

```bash
cd apps/web
npm install
npm run dev
```

Open: http://127.0.0.1:5067

For design changes, start with the files the live site actually serves:

- Exact CSS: `apps/web/public/static/app.css`
- Feed behavior and page rendering: `apps/web/public/static/feed.js`
- Login shell and route wrapper: `apps/web/src/components/LegacyShell.tsx`
- Next route entry points: `apps/web/src/app/`

`frontend/` is kept as the legacy reference. Do not open a frontend-only pull request for a design change; it will not affect `bai.haiinu.com`. If you touch `frontend/app.css`, keep the same CSS in `apps/web/public/static/app.css`.

Run checks before a pull request:

```bash
cd apps/web
npm run typecheck
npm test
npm run build
```

## Legacy Flask app

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
LAB_FEED_SECRET=dev LAB_FEED_DB=lab-feed.dev.db venv/bin/python app.py
```

Open: http://127.0.0.1:5066

## Test

```bash
cd backend
venv/bin/python -m pytest -q
```

## Goodbai API operations

Codex `/goodbai` should use the API-key endpoint instead of the browser login flow:

```text
POST /api/post
X-API-Key: <member-api-key>
User-Agent: BAI-Goodbai-Codex/1.0 (+https://bai.haiinu.com)
```

The Flask app validates `X-API-Key` against the active member table before creating a post. If production returns Cloudflare `403`, `Error 1010`, or `browser_signature_banned`, the request was blocked before Flask and is not a BAI password problem.

To rotate a member key without printing it to the terminal:

```bash
python scripts/member_api_key.py --name "학생이름" --rotate --out "../학생이름.api-key.txt"
```

To check that a member exists without exposing the key:

```bash
python scripts/member_api_key.py --name "학생이름" --status
```

Do not commit API key output files. Prefer writing them outside the repo and delivering the file contents to the member through a secure channel.

### Cloudflare rule for `/api/post`

Recommended production policy: keep normal browser protections for the site, but allow the automation endpoint narrowly.

Create a custom rule above broad block/challenge rules:

```text
Rule name: Allow Goodbai API post
Expression:
(http.host eq "bai.haiinu.com" and
 http.request.uri.path eq "/api/post" and
 http.request.method eq "POST" and
 any(lower(http.request.headers.names[*])[*] eq "x-api-key") and
 http.user_agent contains "BAI-Goodbai-Codex/")
Action: Skip
Skip options: Browser Integrity Check, and only the specific WAF/Bot rule that produced Error 1010 if it still fires.
```

Do not skip protections for `/api/login` or `/api/web/post`. The origin app still rejects bad keys with `401`, so Cloudflare should only decide whether this narrow API request may reach Flask.

## Work flow

1. Create a branch.
2. Change live UI code in `apps/web/`, or `backend/` for API work.
3. Run tests.
4. Push the branch and open a pull request.

After a pull request is merged into `main`, the Mac mini launchd job `com.user.bai-website-autodeploy` pulls the repo, runs the React checks/build, syncs `apps/web` to the live service, and restarts `com.user.bai-next`.

## 운영진 PR → 자동 반영

운영진의 코드 변경은 PR로만 받는다. 저장소 write 권한을 가진 운영진이 PR을 열면
`.github/workflows/operator-automerge.yml`이 squash auto-merge를 켠다.
GitHub의 필수 검증이 모두 통과한 뒤 `main`에 병합되고, Mac mini 배포기가 30초 이내에
**격리된 deploy worktree**에서 빌드·배포한다. 개발자가 쓰는 원래 checkout이
더러워도 배포가 멈추지 않는다.

일반 PR에는 별도 승인자가 필요 없다. PI 승인 경로는 `.github/CODEOWNERS`로 좁힌다. 로그인·세션, DB·업로드,
배포·CI 설정, 전체 사이트 진입점, Flask 백엔드 변경만 `@jspark-inu`의 추가
승인이 필요하다. 일반 UI·기능 PR은 운영진 승인만으로 반영한다.

GitHub 저장소에서 한 번 설정할 항목:

1. Settings → General → Pull Requests: **Allow auto-merge** 켜기
2. Settings → Rules → `main` ruleset: PR 필수, 일반 PR 승인 요구 없음,
   `test / pytest`와 `test / react` 상태 검사 필수, force push 금지
3. 같은 ruleset에서 **Require review from Code Owners** 켜기

화면 변경 PR은 반드시 `apps/web/**`를 포함해야 한다. `frontend/**`만 바꾸면
CI가 막는다. 운영진의 시스템 개선 요청 자체는 Git PR이 아니라 인력사무소에서
접수·검토한다.

For a minimal student workflow in Korean, see `STUDENT-GIT-GUIDE.md`.
For a standalone handoff file to send directly to Park Kyung, see `PARK_STUDENT_HANDOFF.md`.

Do not commit `.env`, DB files, backups, virtualenvs, API keys, or generated cache files.
