# Student Information System (Dockerized Django + PostgreSQL)

IT 120 Integrative Programming Technologies II - Final Project

A web-based Student Information System built with **Django** and **PostgreSQL**, packaged with
**Docker** and managed with **Docker Compose**. Staff can log in, register students, search and
filter, view profiles, edit, and delete records.

**Software design pattern:** Repository Pattern (`students/repositories.py`).

**Group members:** Renalyn Laurente, Jan Franscine Herbolingo, John Kirk Emboy

## Architecture

```
Browser --> localhost:8000 --> [web: Django + Gunicorn] --Compose network--> [db: PostgreSQL 16]
                                                                                 |
                                                                        named volume: pgdata
```

| Service | Image | Container | Purpose |
|---|---|---|---|
| `web` | built from `Dockerfile` (Python 3.12) | `sis_web` | Django application served by Gunicorn on port 8000 |
| `db`  | `postgres:16` | `sis_db` | PostgreSQL database, data kept in the `pgdata` volume |

## Prerequisites

- Docker Desktop (Windows or Mac) or Docker Engine with the Compose plugin (Linux)
- Git
- Free port **8000** on your computer

Check your installation:

```bash
docker --version
docker compose version
```

## Build and run

```bash
# 1. Get the code
git clone https://github.com/emboyjohnkirk-stack/student-is.git
cd student-is

# 2. Create your environment file from the template
cp .env.example .env            # Windows PowerShell / CMD: copy .env.example .env

# 3. Open .env and replace the placeholder passwords and secret key
#    (DJANGO_SECRET_KEY, POSTGRES_PASSWORD, DJANGO_SUPERUSER_PASSWORD)

# 4. Build the image and start both services
docker compose up --build -d

# 5. Check that both containers are running (db should be "healthy")
docker compose ps
```

Open **http://localhost:8000** and log in with `DJANGO_SUPERUSER_USERNAME` and
`DJANGO_SUPERUSER_PASSWORD` from your `.env` file.

Optional sample data:

```bash
docker compose exec web python manage.py seed_students
```

Run the automated tests inside the container:

```bash
docker compose exec web python manage.py test
```

## Useful commands

| Purpose | Command |
|---|---|
| Show services | `docker compose ps` |
| Show running containers | `docker ps` |
| View logs | `docker compose logs -f web` |
| Inspect a container | `docker inspect sis_web` |
| Stop a container | `docker stop sis_web` |
| Start a container | `docker start sis_web` |
| Remove a container | `docker rm -f sis_web` |
| Stop everything (keeps data) | `docker compose down` |
| Stop everything and DELETE data | `docker compose down -v` |
| List volumes | `docker volume ls` |
| Open a database shell | `docker compose exec db psql -U <POSTGRES_USER> -d <POSTGRES_DB>` |

## Configuration (environment variables)

All settings come from the `.env` file. Only `.env.example` (placeholders) is committed to Git.

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | `False` for normal use |
| `DJANGO_ALLOWED_HOSTS` | Allowed host names |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Must match the address you open, e.g. `http://localhost:8000` |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Database name, user, and password |
| `DB_HOST`, `DB_PORT` | Where Django finds the database (`db`, `5432`) |
| `DJANGO_SUPERUSER_USERNAME`, `_PASSWORD`, `_EMAIL` | Admin account created on first start |

## Data persistence

PostgreSQL data is stored in the named volume `pgdata`. `docker compose down` keeps it; only
`docker compose down -v` deletes it. The project folder is also bind-mounted into the web
container (`.:/app`) for development.

## Project structure

```
config/             Django settings, urls, wsgi
students/           App: models.py, repositories.py (design pattern), views.py, forms.py,
                    templates/, migrations/, tests.py, management/
templates/          Shared base template
docs/               Design pattern write-up and Docker command list
Dockerfile          Builds the web image
docker-compose.yml  web + db services, ports, volumes, environment variables
entrypoint.sh       Waits for the database, migrates, collects static files, creates the admin
requirements.txt    Python dependencies
.env.example        Configuration template (the real .env is git-ignored)
```

## Troubleshooting

- **`port is already allocated` (port 8000):** another container or program uses the port. Stop it
  (`docker ps`, then `docker stop <name>`), or change `"8000:8000"` in `docker-compose.yml` to
  `"8001:8000"`, set `DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8001` in `.env`, and open
  http://localhost:8001.
- **`password authentication failed for user`:** PostgreSQL only reads `POSTGRES_PASSWORD` the
  first time the volume is created. If you changed the password afterwards, run
  `docker compose down -v` and then `docker compose up --build -d`.
- **Login page shows a CSRF error:** `DJANGO_CSRF_TRUSTED_ORIGINS` in `.env` must match the address
  in your browser (same host and port).
- **`entrypoint.sh` error on Windows:** the file must use LF line endings. The included
  `.gitattributes` handles this when cloning.
- **Web container keeps restarting:** run `docker compose logs --tail 50 web` to see the reason.
