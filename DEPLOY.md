# Развёртывание ЧИБГУрёнок

Схема: **Nginx Proxy Manager** принимает HTTPS на домене и раздаёт запросы по двум контейнерам, которыми управляет **Portainer**.

```mermaid
flowchart TD
    U[Браузер] -->|https://chibgurenok-olympiad.duckdns.org| N[Nginx Proxy Manager]
    N -->|/| F[frontend :8080 — статика Vue]
    N -->|/api, /storage| B[backend :5000 — FastAPI]
    B --> V[(том chibgurenok-olympiad-data: БД и загрузки)]
```

**Компилировать фронтенд вручную не нужно.** Сборка (`npm run build`) выполняется внутри Docker при сборке образа (`.docker/Dockerfile.frontend`). На сервере не нужны ни Node, ни Python, только Docker.

Что где настраивается:

| Задача | Где |
|---|---|
| Сборка образов, запуск, перезапуск, тома, переменные | Portainer |
| Домен, HTTPS-сертификат, маршрутизация `/api` и `/storage` | Nginx Proxy Manager |
| DNS-имя | DuckDNS |
| Код и конфигурация образов | этот репозиторий |

## 1. Подготовка

1. **DuckDNS.** Домен `chibgurenok-olympiad.duckdns.org` должен указывать на внешний IP вашего роутера.
2. **Роутер.** Пробросьте порты **80** и **443** на `192.168.0.75` (Nginx Proxy Manager). Порты Portainer (9443), панели NPM (81), `8080` и `5000` наружу **не** пробрасывайте.
3. **Сгенерируйте `SECRET_KEY`** (любой Linux/macOS или WSL):
   ```bash
   python3 -c "import secrets; print(secrets.token_hex(32))"
   ```
   > Ключ, который раньше был прописан в `docker-compose.yml`, и ключи из старых версий лежат в истории git. Считайте их скомпрометированными и не используйте.

## 2. Portainer: создание стека

1. Откройте `https://192.168.0.75:9443` → выберите окружение → **Stacks → Add stack**.
2. **Name:** `chibgurenok-olympiad`.
3. **Build method: Repository**:
   - **Repository URL:** `https://github.com/Eunecod/Chibgurenok-Olympiad`
   - **Repository reference:** `refs/heads/main`
   - **Compose path:** `docker-compose.yml`
   - Репозиторий публичный, авторизация не нужна. Для приватного включите **Authentication** и укажите GitHub-токен.
4. **Environment variables** (кнопка *Add an environment variable*):

   | Имя | Значение |
   |---|---|
   | `SECRET_KEY` | ключ из шага 1 (**обязательно**) |
   | `COOKIE_SECURE` | `true` |
   | `TIMEZONE` | `Asia/Chita` (или ваш пояс) |
   | `FRONTEND_PORT` | `8080` |
   | `BACKEND_PORT` | `5000` |

   Если порты 8080 или 5000 заняты, выберите другие и используйте их ниже.
5. Нажмите **Deploy the stack**. Первая сборка занимает несколько минут (устанавливается `npm ci`, собирается фронтенд).
6. Проверьте: в списке контейнеров у `backend` статус **healthy**, у `frontend` — **healthy**. Проверка вручную: `http://192.168.0.75:5000/api/health` должна вернуть `{"status":"ok"}`.

## 3. Nginx Proxy Manager

`http://192.168.0.75:81` → **Hosts → Proxy Hosts → Add Proxy Host**.

**Вкладка Details**
- **Domain Names:** `chibgurenok-olympiad.duckdns.org`
- **Scheme:** `http`
- **Forward Hostname / IP:** `192.168.0.75`
- **Forward Port:** `8080` (frontend)
- включите **Block Common Exploits**; **Websockets Support** не нужен.

**Вкладка Custom locations** — добавьте две записи (*Add location*):

| Define location | Scheme | Forward Hostname / IP | Forward Port |
|---|---|---|---|
| `/api` | `http` | `192.168.0.75` | `5000` |
| `/storage` | `http` | `192.168.0.75` | `5000` |

> В полях пути forward не заполняйте: путь `/api/...` должен дойти до backend без изменений.

**Вкладка Advanced** — загрузка файлов до 20 МБ (лимит приложения), поэтому поднимем лимит прокси:
```nginx
client_max_body_size 25m;
```

**Вкладка SSL**
- **SSL Certificate:** *Request a new SSL Certificate* (Let's Encrypt)
- включите **Force SSL** и **HTTP/2 Support**; по желанию **HSTS Enabled** (после того, как убедитесь, что HTTPS работает)
- примите условия Let's Encrypt и укажите email.

Если порт 80 пробросить нельзя, используйте *DNS Challenge* с провайдером DuckDNS и токеном из личного кабинета DuckDNS.

Откройте `https://chibgurenok-olympiad.duckdns.org` — должна загрузиться главная страница.

## 4. Первый администратор

Через сайт его не создать (создавать админов может только админ). Выполните один раз:

- **Portainer:** Containers → `…backend…` → **Console** → *Command:* `/bin/sh` → **Connect**, затем:
  ```sh
  olympiad create-admin
  ```
- или на сервере по SSH: `docker exec -it <имя_контейнера_backend> olympiad create-admin`.

Введите ФИО, логин (от 3 символов) и пароль (от 8). Затем войдите на сайте и добавляйте остальных администраторов из меню «Администратор».

## 5. Перенос старых данных

Если на сервере уже есть база и загрузки из прошлой версии, скопируйте их в новый том **до** первого использования сайта (контейнер `backend` должен быть запущен):

```bash
docker cp /путь/к/старому/app.db <backend>:/data/database/app.db
docker cp /путь/к/старому/storage/upload <backend>:/data/storage/upload
docker exec -u root <backend> chown -R app:app /data
docker restart <backend>
```

Файл `backend/database/app.db` из репозитория — это локальная база разработки. Она находится под git вопреки `.gitignore`; уберите её из индекса: `git rm --cached backend/database/app.db`.

## 6. Обновление

1. `git push` изменений в ветку `main`.
2. Portainer → Stacks → `chibgurenok-olympiad` → **Pull and redeploy** (включите *Re-pull image and redeploy*, если опция есть). Образы пересоберутся. Если новых изменений на сайте нет, выполните **Update the stack** с включённой пересборкой.
3. Для автоматического обновления включите в стеке **Automatic updates** (по интервалу или через Webhook).

Данные (БД и загрузки) лежат в томе `chibgurenok-olympiad-data` и при обновлении сохраняются. **Не удаляйте стек с опцией удаления томов.**

## 7. Резервное копирование

БД и загрузки находятся в томе `chibgurenok-olympiad-data`. Простой вариант — скрипт ниже (создаёт `backups/<дата>/app.db` и `upload.tar`):

```bash
bash scripts/server.sh backup
```

Скрипт использует `docker compose` из каталога репозитория, поэтому его нужно запускать в клоне репозитория на сервере и после того, как стек уже запущен. Для Portainer-стека достаточно выполнять его с тем же именем проекта, либо скопировать БД вручную: `docker cp <backend>:/data/database/app.db ./app.db`.

## Запуск без Portainer (скриптом)

Если нужно поднять всё одной командой на Linux-сервере (всё это тоже работает в Docker):

```bash
git clone https://github.com/Eunecod/Chibgurenok-Olympiad.git
cd Chibgurenok-Olympiad
bash scripts/server.sh up       # создаст .env с SECRET_KEY, соберёт и запустит, дождётся healthy
bash scripts/server.sh admin    # первый администратор
```

Остальные команды: `update`, `backup`, `status`, `logs [сервис]`, `down`. Настройка Nginx Proxy Manager — по разделу 3. Один и тот же стек не следует одновременно вести через Portainer и через скрипт.

## Диагностика

| Симптом | Причина и решение |
|---|---|
| Стек не создаётся: «Задайте SECRET_KEY» | Не задана переменная `SECRET_KEY` в Portainer |
| Сайт открывается, вход не работает | Проверьте `COOKIE_SECURE=true` только при HTTPS; при доступе по `http://` cookie не сохранится |
| Запросы `/api/...` возвращают HTML главной | Не добавлена custom location `/api` в NPM |
| Картинки олимпиад не отображаются | Не добавлена custom location `/storage` в NPM |
| Загрузка файла: `413` | Не добавлен `client_max_body_size` в Advanced NPM |
| `backend` не healthy | Логи контейнера: чаще всего права на том (`chown -R app:app /data`) |
| После обновления все вышли из аккаунта | Менялся `SECRET_KEY` — это ожидаемо |
