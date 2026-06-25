# 3-Tier Multi-Container Application Stack

This repository is dedicated to practicing Docker and multi-container orchestration using Docker Compose. It features a complete 3-tier production-ready architecture linking a Python Flask web application, a PostgreSQL relational database, and a Redis in-memory cache—all isolated within custom networks and guarded by native healthchecks.

---

## Architecture Design

The infrastructure splits your environment into isolated, secure network boundaries to enforce the principle of least privilege:
* **Frontend Web Layer**: Python Flask application. Bridges outside requests with backend services (accessible on host port `5000`).
* **Database Storage Layer**: PostgreSQL relational database backed by a persistent named storage volume.
* **Caching Memory Layer**: Redis key-value store handling app metric increments.
* **Network Segregation**: Two explicit network bridges (`web_network` and `data_network`). The storage layers are locked entirely inside `data_network`, keeping them hidden from the public internet.

---

## Prerequisites

Before getting started, ensure you have the following engineering tools installed on your host machine:
* [Docker desktop](https://www.docker.com/products/docker-desktop/)
* Git

---

## Configuration Setup (`.env`)

Before launching the cluster, create a `.env` file in the root directory of this project to hold your runtime parameters securely:

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=secure_password
POSTGRES_DB=app_db
POSTGRES_HOST_PORT=5432

BACKEND_PORT=5000
BACKEND_HOST_PORT=5000
```

---

## Deployment Workflows

### 1. Build and Start the Stack
Run the orchestration command in detached background mode. This will read your `Dockerfile`, download Alpine base dependencies, install necessary Python packages, and boot up all elements sequentially:
```powershell
docker compose up -d --build
```

### 2. Verify Application Health
Check your container status table to confirm that healthchecks are compiling correctly:
```powershell
docker compose ps
```
*The database and cache containers should display `(healthy)` under the status column before the web application boots up.*

### 3. Test in the Browser
Open your favorite web browser and navigate to:
```text
http://localhost:5000
```
Refresh the page a few times. You will watch your visit count increment seamlessly as Flask writes to Redis and logs timestamps to PostgreSQL.

---

## Horizontal Scaling Tests

To simulate cluster load handling, you can easily spin up multiple concurrent instances of your web app:

1. Bring down the active stack:
   ```powershell
   docker compose down
   ```
2. Re-launch with multiple scaled instances:
   ```powershell
   docker compose up -d --scale web=3
   ```
Docker will dynamically assign random free high-range host ports to the new instances, completely eliminating local port mapping collision errors.

---

## Complete System Clean Up

To gracefully stop active system processes and purge local transient virtual networks without losing your underlying database metrics, execute:
```powershell
docker compose down
```
*(Your persistent PostgreSQL database records will remain safe and sound inside the named volume `pg_production_data` even after running a total system teardown).*
