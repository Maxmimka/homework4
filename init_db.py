"""Создаёт таблицы и заполняет пустую БД демонстрационными постами."""

from database import SessionLocal
from models import Base, Comment, Post
from database import engine


def init_db() -> None:
    """Безопасно добавляет начальные записи только в пустую таблицу."""
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        if db.query(Post).first():
            return
        first = Post(title="Привет, мир!", author="admin", views=10, likes=3,
                     content="Это первый пост в нашей социальной сети. Здесь достаточно текста для превью.")
        second = Post(title="Второй пост", author="user123", views=5, likes=1,
                      content="Это второй пост с более интересным содержанием.")
        db.add_all([first, second])
        db.flush()
        db.add_all([
            Comment(post_id=first.id, author="user456", content="Отличный пост!"),
            Comment(post_id=first.id, author="user789", content="Согласен с автором."),
        ])
        db.commit()


if __name__ == "__main__":
    init_db()
    print("База данных инициализирована.")
