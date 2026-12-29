"""FastAPI-приложение учебного блога."""

from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

import crud
from database import get_db

app = FastAPI(title="Учебный блог", description="Посты, комментарии и JSON API")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse, summary="Лента постов")
def read_posts(request: Request, db: Session = Depends(get_db)):
    """Показывает заголовки, превью, автора и счётчики постов."""
    return templates.TemplateResponse(request, "index.html", {"posts": crud.get_posts(db)})


@app.get("/posts/{post_id}", response_class=HTMLResponse, summary="Страница поста")
def read_post(request: Request, post_id: int, db: Session = Depends(get_db)):
    """Показывает пост с комментариями и увеличивает число просмотров."""
    post = crud.get_post(db, post_id)
    post.views += 1
    db.commit()
    db.refresh(post)
    return templates.TemplateResponse(request, "post.html", {
        "post": post, "comments": crud.get_comments_by_post(db, post_id),
    })


@app.get("/search", response_class=HTMLResponse, summary="Поиск постов")
def search(request: Request, s: str = "", db: Session = Depends(get_db)):
    """Ищет заголовки и тексты по параметру s."""
    posts = crud.search_posts(db, s) if s.strip() else []
    return templates.TemplateResponse(request, "search.html", {"posts": posts, "query": s})


@app.get("/users/{username}", response_class=HTMLResponse, summary="Посты автора")
def user_posts(request: Request, username: str, db: Session = Depends(get_db)):
    """Показывает публикации одного пользователя."""
    return templates.TemplateResponse(request, "user.html", {
        "posts": crud.get_posts_by_user(db, username), "username": username,
    })


def serialize_post(post):
    """Преобразует ORM-пост в объект JSON API."""
    return {"id": post.id, "title": post.title, "author": post.author,
            "content": post.content, "views": post.views, "likes": post.likes}


@app.get("/api/posts", summary="Список постов в JSON")
def api_posts(db: Session = Depends(get_db)):
    """Возвращает публикации для клиентов API."""
    return [serialize_post(post) for post in crud.get_posts(db)]


@app.get("/api/posts/{post_id}", summary="Один пост в JSON")
def api_post(post_id: int, db: Session = Depends(get_db)):
    """Возвращает подробности одной публикации."""
    return serialize_post(crud.get_post(db, post_id))


@app.post("/posts/create", summary="Создать пост")
def create_post(title: str = Form(...), content: str = Form(...),
                author: str = Form(...), db: Session = Depends(get_db)):
    """Сохраняет пост из HTML-формы и перенаправляет на него."""
    post = crud.create_post(db, title, content, author)
    return RedirectResponse(url=f"/posts/{post.id}", status_code=303)


@app.post("/posts/{post_id}/comment", summary="Добавить комментарий")
def add_comment(post_id: int, author: str = Form(...), content: str = Form(...),
                db: Session = Depends(get_db)):
    """Добавляет комментарий и возвращает пользователя на пост."""
    crud.add_comment(db, post_id, author, content)
    return RedirectResponse(url=f"/posts/{post_id}", status_code=303)
