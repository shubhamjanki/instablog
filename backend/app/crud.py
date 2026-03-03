from sqlalchemy.orm import Session

from . import models, schemas


def create_blog(db: Session, blog: schemas.BlogCreate) -> models.Blog:
    db_blog = models.Blog(**blog.dict())
    db.add(db_blog)
    db.commit()
    db.refresh(db_blog)
    return db_blog


def get_blogs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Blog).offset(skip).limit(limit).all()
