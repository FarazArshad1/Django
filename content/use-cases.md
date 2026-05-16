# Use Cases & Examples

## List all posts

```bash
curl -s http://127.0.0.1:8000/blog/ | jq .
```

## Get one post

```bash
curl -s http://127.0.0.1:8000/blog/1/
```

Use **Replay** (rocket button) on any operation in the API reference to send requests from the docs UI.
