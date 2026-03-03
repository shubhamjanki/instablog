from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, crud, services
from ..deps import get_db

router = APIRouter()


@router.post("/process", response_model=schemas.BlogResponse)
def process_reel(url: str, db: Session = Depends(get_db)):
    # call service to process
    try:
        result = services.process_url(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    # save to database
    blog_in = schemas.BlogCreate(**result)
    db_blog = crud.create_blog(db, blog_in)
    return db_blog


@router.get("/blogs", response_model=List[schemas.BlogResponse])
def list_blogs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_blogs(db, skip=skip, limit=limit)
