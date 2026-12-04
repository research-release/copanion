# Copanion Docker Deployment Guide

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) installed (20.10+ recommended)
- Git access to this repository
- An Azure OpenAI or OpenAI API key
- (EntraID mode only) [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli) installed on the host machine

---

## Quick Start

### 1. Clone the Repository

```bash
git clone <repo_url> copanion
cd copanion
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set the following key values:

| Setting | Description | Example |
|---------|-------------|---------|
| `API_TYPE` | Auth mode: `EntraID` (Azure AD) or `APIKey` | `EntraID` |
| `OPENAI_API_KEY` | API key (required for `APIKey` mode) | `sk-...` |
| `OPENAI_BASE_URL` | API endpoint | `https://your-resource.openai.azure.com/` |
| `OPENAI_MODEL` | Model name | `gpt-4o` |
| `FILE_BASE_PATH` | **Must be `/data`** (container path) | `/data` |

> **Important**: `FILE_BASE_PATH` must be set to `/data` when running in Docker. This is the container-internal data directory that gets mapped to the host via volume mount.

Optional settings:

```env
# Academic search (auto-research skill)
S2_API_KEY=your_semantic_scholar_key
OPENALEX_EMAIL=your@email.com

# Scheduler
SCHEDULER_ENABLED=true
SCHEDULER_TIMEZONE=Asia/Shanghai

# Fully autonomous research (skip human approval gates)
BYPASS_APPROVALS=false
```

### 3. Azure Login (EntraID Mode Only)

If `API_TYPE=EntraID`, log in to Azure on the **host machine** first:

```bash
az login
```

Skip this step if using `API_TYPE=APIKey`.

### 4. Build the Image

```bash
docker build -t copanion .
```

The first build takes ~10-20 minutes (LaTeX, Playwright, Azure CLI, etc.). Subsequent builds use cache and are much faster.

> **Note**: The `.env` file is copied into the image during build (via `COPY .env* /app/`). This allows `python-dotenv` to load it at runtime, which correctly handles inline comments (unlike Docker's `--env-file` flag). **Do not push the image to a public registry** if it contains sensitive keys.

### 5. Run the Container

**EntraID mode** (mount Azure credentials):

```bash
docker run -d --name copanion \
  -v ~/copanion-data:/data \
  -v ~/.azure:/root/.azure \
  -p 8001:8000 \
  copanion
```

**APIKey mode** (no Azure credentials needed):

```bash
docker run -d --name copanion \
  -v ~/copanion-data:/data \
  -p 8001:8000 \
  copanion
```

Parameter reference:

| Parameter | Description |
|-----------|-------------|
| `-v ~/copanion-data:/data` | Host `~/copanion-data/` ↔ Container `/data` — persists all agent data |
| `-v ~/.azure:/root/.azure` | Mount Azure login credentials (EntraID only, **must be read-write**) |
| `-p 8001:8000` | Map host port 8001 → container port 8000 (change `8001` if it conflicts) |

> **Why not `:ro` for `.azure`?** Azure CLI needs to write session cache files (`az.sess`). Read-only mount will cause authentication failures.

### 6. Verify Deployment

```bash
# Check container logs
docker logs -f copanion

# Test API availability
curl http://localhost:8001/docs
```

You should see log lines like:
```
Agent initialized (max_steps=1000, memory=enabled, skills=25 skills)
Uvicorn running on http://0.0.0.0:8000
```

### 7. Access the Service

| URL | Description |
|-----|-------------|
| `http://localhost:8001` | Web chat UI |
| `http://localhost:8001/docs` | Swagger API docs |
| `ws://localhost:8001/ws` | WebSocket (streaming + abort) |
| `http://localhost:8001/agents` | ACP agent discovery |

---

## Accessing from a Local Machine (Remote Server)

If Docker is running on a remote server, use **SSH port forwarding** to access the UI from your local machine.

On your **local machine** terminal:

```bash
ssh -L 9001:localhost:8001 <your-ssh-host> -N
```

For example, if your SSH config has:
```
Host myserver
  HostName myserver.example.com
  IdentityFile ~/.ssh/id_ed25519
  User myuser
```

Then run:
```bash
ssh -L 9001:localhost:8001 myserver -N
```

Keep this terminal open, then visit `http://localhost:9001` in your local browser.

> **Tip**: If a port is already in use (`Permission denied` or `Address already in use`), try a different local port (e.g., `9002`, `9003`).

Alternatively, if you use **VS Code Remote SSH**, go to the **PORTS** tab in the bottom panel, click **Forward a Port**, enter `8001`, and open `http://localhost:8001` directly.

---

## Data Persistence

Container `/data` is mapped to the host via volume mount:

```
~/copanion-data/
├── memory/               # ChromaDB vector store (long-term memory)
├── scheduler/            # Scheduled task data
├── logs/copanion.log     # Runtime logs
├── tmp/                  # Temporary files (screenshots, etc.)
├── user-files/           # Uploaded files
├── skills/               # Learned skills
├── research/             # Auto-research output (papers, data)
└── user_preferences.json # User preference settings
```

---

## Common Operations

```bash
# Stop the container
docker stop copanion

# Start a stopped container
docker start copanion

# View live logs
docker logs -f copanion

# Open a shell inside the container
docker exec -it copanion bash

# Remove the container (data is preserved in the host volume)
docker rm -f copanion
```

## Updating

```bash
git pull
docker build -t copanion .
docker rm -f copanion

# Re-run (same as Step 5)
docker run -d --name copanion \
  -v ~/copanion-data:/data \
  -v ~/.azure:/root/.azure \
  -p 8001:8000 \
  copanion
```

The host volume `~/copanion-data/` is not affected by container removal — memory, logs, and preferences are preserved.

---

## Multi-User Deployment

Launch isolated instances for different users:

```bash
# Alice — port 8001
docker run -d --name copanion-alice \
  -e API_PORT=8001 \
  -v ~/copanion-data/alice:/data \
  -v ~/.azure:/root/.azure \
  -p 8001:8001 \
  copanion

# Bob — port 8002
docker run -d --name copanion-bob \
  -e API_PORT=8002 \
  -v ~/copanion-data/bob:/data \
  -v ~/.azure:/root/.azure \
  -p 8002:8002 \
  copanion
```

Each instance gets fully isolated data under its own volume.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Container exits immediately | Run `docker logs copanion` to check error messages |
| Cannot access the API | Ensure `API_HOST=0.0.0.0` in `.env` |
| Azure auth fails | Re-run `az login` on the host; ensure `~/.azure` is mounted **without** `:ro` |
| Port already in use | Change the host port: `-p 9001:8000` instead of `-p 8001:8000` |
| `--env-file` parsing errors | Do **not** use `--env-file .env` — the `.env` is baked into the image and loaded by `python-dotenv` which handles inline comments correctly |
| Chinese screenshot garbled | CJK fonts are pre-installed in the image; this should not occur |
| LaTeX compilation fails | TexLive is pre-installed; for missing packages, enter the container and run `tlmgr install <pkg>` |
