# Запуск лабораторной №6 в WSL

Все команды выполняются в Ubuntu/WSL из корня lab6. Docker Desktop должен быть запущен с WSL Integration либо в WSL должен работать Docker Engine с Compose v2.

## Проверка

```bash
docker version
docker compose version
sudo apt update && sudo apt install -y jq curl
docker run --rm hello-world
```

## nginx (задания 2–4)

```bash
docker run -d --name "${USER}-my-nginx" -p 8000:80 nginx:alpine3.20
docker ps
curl -I http://localhost:8000
docker logs "${USER}-my-nginx"
docker inspect "${USER}-my-nginx" | jq -r '.[0].Created'
docker inspect "${USER}-my-nginx" | jq -r '.[0].Config.Env[] | select(startswith("NGINX_VERSION=")) | split("=")[1]'
docker inspect "${USER}-my-nginx" | jq -r '.[0].NetworkSettings.Networks[] | .IPAddress'
```

Откройте http://localhost:8000 и обновите страницу несколько раз; снова выполните docker logs.

## Python (задание 5)

```bash
docker build -t lab6-python ./backend
```

## Java (задание 6)

```bash
docker build -f java/plain.Dockerfile -t javaapp:huge java
docker build -f java/multi-stage.Dockerfile -t javaapp:slim java
docker images javaapp
docker run -d --name lab6-java-huge -p 8081:8080 javaapp:huge
docker run -d --name lab6-java-slim -p 8082:8080 javaapp:slim
curl http://localhost:8081/api/v1/system
curl http://localhost:8082/api/v1/system
```

Имя репозитория в Docker обязано быть в нижнем регистре, поэтому javaapp вместо javaApp. Если указанный в методичке старый Maven-тег недоступен, согласуйте замену на maven:3.9-eclipse-temurin-17 в обоих Dockerfile. Размеры берутся из реального вывода docker images.

## Docker Compose (задание 7)

```bash
docker compose config -q
docker compose up -d --build
docker compose ps
docker compose logs --tail=50
curl http://localhost/api/v1/users/
```

Откройте http://localhost и добавьте пользователя через интерфейс. Проверьте список, обновление страницы и удаление. Если порт 80 занят, измените строку 127.0.0.1:80:80 на 127.0.0.1:8083:80 в docker-compose.yml и откройте http://localhost:8083. Если 8080 занят, измените только порт хоста для api.

## Остановка

```bash
docker compose down
docker stop "${USER}-my-nginx" lab6-java-huge lab6-java-slim
docker rm "${USER}-my-nginx" lab6-java-huge lab6-java-slim
```

Не используйте docker compose down -v, если нужно сохранить БД.

## Изменения исходника

- Добавлены Dockerfile для backend и два Dockerfile для Java, docker-compose.yml, backend/.env (из .env.example), backend/.dockerignore и эта инструкция.
- backend/README.md перекодирован из Windows-1251 в UTF-8 для сборки пакета.
- backend/src/user_backend/db/session.py: явно указан драйвер postgresql+psycopg2, так как в SQLAlchemy 2.1 драйвер по умолчанию изменился, а исходные зависимости содержат psycopg2-binary.
- backend/src/user_backend/routers/user.py: получение ORM-объектов через scalars() вместо получения строк Row (для GET/PUT). Это необходимо, чтобы приложение могло отображать и изменять записи.
- Java, nginx, фронтенд, зависимости и lock-файл не менялись.

Проверены структура, конфигурация YAML, синтаксис Python и состав архива. Реальный запуск Docker требуется выполнить в WSL: в среде подготовки Docker недоступен.
