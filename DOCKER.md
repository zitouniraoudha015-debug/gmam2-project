# Run WATTan with Docker

Open Docker Desktop in Linux container mode. Copy the Docker setup into the TEIP project root after installing the current WATTan and Report Generation files. Run the commands from that root.

```powershell
Set-Location -LiteralPath "C:\Users\Adam\Desktop\TEIP"
docker compose up --build -d
docker compose ps
```

Open [WATTan](http://localhost:8080). View logs with `docker compose logs -f wattan` and stop the container with `docker compose down`.

## Data and settings

- The app image contains FastAPI, the models and the built React interface. Its host port binds only to localhost for a local run.
- Compose mounts `./data` at `/app/data`. Report PDFs, model outputs and the RAG index stay in the local repository's data folder. Legacy artifacts use a named Docker volume.
- Compose loads the repo's existing `.env` at runtime. If you do not have one, create an empty `.env` before running Compose. Keep custom data paths relative to the project root, or use Linux container paths such as `/app/data/…` instead of absolute Windows paths.
- Report Generation runs locally. OpenRouter-powered features use your existing runtime settings.
- The default image runs the M2 diagnostic hashing workflow. For optional Qwen diagnostics, set `INSTALL_M2_QWEN=true` in `.env` before building. The Qwen path additionally needs access to its model weights.
- The first build downloads base images and dependencies. Subsequent builds can reuse the dependency layers.

To confirm the running app can make reports, visit **Report Generation** or open [report options](http://localhost:8080/api/v1/report-generation/options).
