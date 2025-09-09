# SSE with FastAPI and Next.js

The Next.js `/api/process-stream` route proxies the FastAPI `/runs-stream` route.

Together they expose a simulation of a long running task, with graphical updates to the Next.js frontend.

![SSE Demo](sse.gif)


# Setup

## Python FastAPI Backend

### Install uv

[uv](https://docs.astral.sh/uv/getting-started/installation/) not `pip`

**Standalone installer (macOS/Linux):**

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Setup virtual environment for backend & install dependencies

This should use the pinned Python version in the `.python-version` file.

```sh
uv venv
```

### Activate the venv

```sh
source .venv/bin/activate
```

### Sync dependencies

```sh
uv sync
```

### (Optional) Populate `./api/.env.local` with the port (if you want)

```yaml
PORT=3001
```

### Run the backend (with reloading)

```sh
uv run app.py --server --reload
```

## Next.js Frontend

### Install pnpm

This project uses pnpm for dependency management. Install it globally:

```sh
npm install -g pnpm
```

### Navigate to the frontend directory

```sh
cd frontend
```

### Install dependencies

```sh
pnpm install
```

### Run the development server

```sh
pnpm dev
```

The frontend will be available at [http://localhost:3000](http://localhost:3000).

