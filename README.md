# urirun-connector-teams

Secret-safe Microsoft Teams Workflow/Incoming Webhook adapter for `urirun`.

Routes:

- `teams://host/message/command/send` — sends a title and message text.
- `teams://host/doctor/query/report` — reports whether the webhook is configured.

Set `TEAMS_WEBHOOK_URL` in the node environment. The secret URL never appears in the URI-process payload, result, or logs.
