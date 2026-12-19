# Docker Command 

```bash
# Versions
docker --version
docker compose version

# Build the image
docker build -t sis-web .
docker images

# Start and check the services
docker compose up --build -d
docker compose ps
docker compose logs web

# Containers
docker ps
docker ps -a
docker logs sis_web
docker inspect sis_web
docker stop sis_web
docker start sis_web
docker rm -f sis_web
docker compose up -d            # recreate sis_web

# Volumes (the volume name is <folder-name>_pgdata)
docker volume ls
docker volume inspect student-is_pgdata

# Application and database communication
docker compose exec web python manage.py seed_students
docker compose exec db psql -U <POSTGRES_USER> -d <POSTGRES_DB> -c "SELECT student_id, last_name FROM students_student;"

# Persistence proof (do NOT use -v)
docker compose down
docker compose up -d

# Tests
docker compose exec web python manage.py test

# Cleanup
docker compose down        # keep data
docker compose down -v     # delete data volume
```
