# secret-transferring-service

One-time secret sharing HTTP service built with FastAPI and Redis. Secrets are stored with a TTL, protected by a numeric password, and deleted immediately upon successful retrieval.

## Requirements

- Python 3.14+
- Redis (or Docker Compose for local development)

## Configuration

| Environment variable | Default | Description |
| --- | --- | --- |
| `REDIS_DSN` (or `STACKHERO_REDIS_URL_TLS`) | `redis://redis` | Redis connection URL |
| `PORT` | `5000` | Port used when running `app.py` directly |

## Commands

- Install dependencies: `make setup`
- Run tests: `make test`
- Run typechecks and linters: `make lint`
- Run wemake-python-styleguide checks: `make wps`
- Format code: `make format`
- Start with Docker Compose: `make start`
- Stop Docker Compose: `make stop`

## API Usage

### Health check

```bash
curl -X GET 'http://localhost:5000/ping'
```

Response: `pong`

### Create secret

```bash
curl -X POST 'http://localhost:5000/create_secret' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "expire": 10000,
    "message": "some message",
    "password": "01234"
  }'
```

Response:

```json
{
  "expire": 10000,
  "token": "116cf556-3d80-4e19-ba2c-5d6dd8008a00"
}
```

Constraints:
- `expire`: integer between `10` and `10000` seconds
- `message`: string between `1` and `10000` characters
- `password`: 5 to 12 ASCII digits

### Check secret

Retrieves and deletes the secret on the first valid request.

```bash
curl -X POST 'http://localhost:5000/check_secret/116cf556-3d80-4e19-ba2c-5d6dd8008a00' \
  -H 'accept: application/json' \
  -H 'Content-Type: application/json' \
  -d '{
    "password": "01234"
  }'
```

Response:

```json
{
  "message": "some message",
  "success": true
}
```
