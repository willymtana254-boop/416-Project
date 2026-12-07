## Run with Docker

Docker runs the app with Gunicorn (a production web server) and keeps the database, the secret key
and the reference-note index in a named volume, so they survive restarts and rebuilds.

1. Create your settings file and add your key. Do not commit `.env`.
   ```powershell
   Copy-Item .env.example .env
   ```
   Put `GEMINI_API_KEY=...` in it. For anything other than a quick test, also add a long random
   `SECRET_KEY=...`.
2. Build and start:
   ```powershell
   docker compose up --build -d
   ```
3. **Build the reference-note index once** (it lives in the volume, not in the image). Without it the
   assistant still answers, but without the reference notes:
   ```powershell
   docker compose exec meditech python manage.py index
   ```
4. Open http://localhost:5000. Check readiness at http://localhost:5000/api/health: it should show
   `"status": "ok"`, `"apiKeyConfigured": true` and `"retrievalIndex": true`.

Useful commands:
```powershell
docker compose ps
docker compose logs -f meditech
docker compose exec meditech python manage.py clinician   # create a clinician account
docker compose down                                       # stop, keep the data
docker compose down -v                                    # stop AND delete the saved database
```

### Putting it on the internet (HTTPS)
Run the container behind a reverse proxy that handles HTTPS (for example Caddy or Nginx), then set these
in `.env`:
```
SESSION_COOKIE_SECURE=1
BEHIND_PROXY=1
```
`SESSION_COOKIE_SECURE=1` is only for HTTPS: over plain http, sign-in cookies are refused.
`BEHIND_PROXY=1` makes the app read the visitor's real address from the proxy; without it every visitor
looks like the proxy, and login rate limits would apply to everyone at once. Set it only when a proxy is
really in front.

Back up the data volume before deleting it, because it holds all saved assessments.
