# AI Agent Guidelines for Contract Checker Backend

Welcome to the Contract Checker Backend project. This is a Django REST Framework (DRF) project configured for asynchronous APIs using an ASGI server. Please strictly adhere to the following guidelines when contributing to this repository.

## Architecture and Structure

This project follows a clean code architecture.

- **`apps/`**: Features live in separate applications within this folder.
- **`config/`**: Contains the core setup, configuration, and settings of the Django project.
- **`shared/`**: Contains shared code, utilities, and reusable services. Always check here before writing a new service to avoid duplication.

## Coding Standards

### Clean Code & Readability

- **Self-Documenting Code**: Write readable, expressive code. **Do NOT write code comments**. Let the code explain itself.
- **No After-Task Documentation**: Do NOT create documentation files (like task summaries or readmes) for a task after completion.
- **Explicit Documentation Requests**: If explicitly prompted to generate documentation, generate it in the `core/docs` folder.
- **File Separation**: Write code in separate, dedicated files based on responsibility (e.g., `views.py`, `services.py`).
- **Separation of concerns**: Developing an api should follow this struction : views.py (For http input output handling with serializer), services.py(For business logic, create, update, delete) -> selectors.py(For fetching data from db if necessary). So that will maintain Command-Query-Separation principal.

### Services & Functions

- **Functional Approach**: Do NOT use classes for services. Use functional programming paradigms.
- **Type Hinting**:
  - Always write types in a separate file (e.g., `types.py`) within each app.
  - Always explicitly specify argument (prop) types and return types when creating a service function.

### Database Operations

- **Query Optimization**: **NEVER write N+1 queries**. Always use `select_related` and `prefetch_related` appropriately to optimize database access, especially given the async nature of the project.
  s

### Testing

- **No Tests**: Do NOT write test cases in this project. Focus entirely on the implementation and clean architecture.

## Summary Checklist for Agents

1. Maintain the existing `apps/`, `config/`, and `shared/` architecture.
2. Use async capabilities appropriately.
3. Check `shared/` for reusable code.
4. Separate concerns (`views.py`, `services.py`,`selectors.py` `types.py`).
5. Use functions for services, not classes.
6. Provide strict type hints for all service functions.
7. Avoid N+1 queries.
8. No test cases.
9. No comments, write readable code.
10. No post-task documentation.
11. Generate explicitly requested documentation in `config/docs`.

