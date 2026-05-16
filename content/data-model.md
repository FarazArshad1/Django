# Data Model

## Post

| Field | Type | Description |
|-------|------|-------------|
| `title` | string | Post title (max 200 characters) |
| `slug` | string | Unique URL slug |
| `body` | string | Article body |
| `status` | string | `DF` (draft) or `PB` (published) |
| `publish` | date-time | Publish timestamp (ISO 8601) |

List responses wrap posts in a `posts` array.
