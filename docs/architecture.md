# Architecture Notes

The implementation follows the repository and service layering requested in `.skills/with_db.md`:

- API routes are thin and defer to workflow/services.
- Repositories isolate database CRUD.
- Services contain business logic.
- LangGraph orchestrates the refund journey.
- WebSockets stream structured logs to the admin dashboard.
