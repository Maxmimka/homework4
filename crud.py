"""Запросы и изменения данных блога."""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Comment, Post


def get_posts(db: Session, skip: int = 0, limit: int = 100) -> list[Post]:
    """Возвращает страницу постов от новых к старым."""
    return list(db.scalars(select(Post).order_by(Post.id.desc()).offset(skip).limit(limit)))


def get_post(db: Session, post_id: int) -> Post:
    """Находит пост или отвечает HTTP 404."""
    post = db.get(Post, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Пост не найден")
    return post


def get_comments_by_post(db: Session, post_id: int) -> list[Comment]:
    """Возвращает комментарии к существующему посту."""
    get_post(db, post_id)
    return list(db.scalars(select(Comment).where(Comment.post_id == post_id)
                           .order_by(Comment.id)))


def search_posts(db: Session, query: str) -> list[Post]:
    """Ищет без учёта регистра по заголовку и содержанию."""
    normalized_query = query.strip().casefold()
    posts = db.scalars(select(Post).order_by(Post.id.desc()))
    return [post for post in posts
            if normalized_query in post.title.casefold()
            or normalized_query in post.content.casefold()]


def get_posts_by_user(db: Session, username: str) -> list[Post]:
    """Возвращает записи автора без учёта регистра имени."""
    normalized_name = username.casefold()
    posts = db.scalars(select(Post).order_by(Post.id.desc()))
    return [post for post in posts if post.author.casefold() == normalized_name]


def create_post(db: Session, title: str, content: str, author: str) -> Post:
    """Создаёт пост и возвращает сохранённый объект."""
    post = Post(title=title.strip(), content=content.strip(), author=author.strip())
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post_id: int) -> None:
    """Удаляет пост; связанные комментарии удаляются каскадно."""
    post = get_post(db, post_id)
    db.delete(post)
    db.commit()


def add_comment(db: Session, post_id: int, author: str, content: str) -> Comment:
    """Добавляет комментарий к существующему посту."""
    get_post(db, post_id)
    comment = Comment(post_id=post_id, author=author.strip(), content=content.strip())
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment
