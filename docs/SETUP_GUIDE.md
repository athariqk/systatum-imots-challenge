# Setup Guide

This project uses `uv` for package management, make sure you have installed `uv` beforehand.

---

For installing all required dependencies, simpy run this at the project root directory:
```bash
> uv sync
```
This will also automatically create a virtual environment.

---

To test the server locally, use either entrypoint.py, uvicorn or fastapi run command.
```bash
# any of these work.
> uvicorn "src.main:app" --host "0.0.0.0" --port 8000 --reload true
> uv run entrypoint.py
> fastapi run src/main.py
