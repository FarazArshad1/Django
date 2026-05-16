# API Overview

| Topic | Detail |
|-------|--------|
| Format | `application/json` |
| Base URL | `http://127.0.0.1:8000` |
| List posts | `GET /blog/` |
| Post detail | `GET /blog/{id}/` |

Successful responses use `200`. Missing published posts return `404`.
