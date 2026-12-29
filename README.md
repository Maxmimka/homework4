# Домашняя работа №4 — социальная сеть на FastAPI

В проекте есть SQLAlchemy-модели постов и комментариев, SQLite, CRUD,
лента, страница поста со счётчиком просмотров, поиск, страница автора,
JSON API, а также формы создания поста и комментария.

Из этой папки выполните:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python init_db.py
uvicorn main:app --reload
```

Откройте `http://127.0.0.1:8000`; Swagger доступен по `/docs`.
