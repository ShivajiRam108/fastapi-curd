from fastapi import FastAPI, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

import models, schemas, crud
from database import engine, Base, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Book CRUD UI")

# Mount static and template directories
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/")
def read_books(request: Request, db: Session = Depends(get_db)):
    books = crud.get_books(db)
    return templates.TemplateResponse("index.html", {"request": request, "books": books})

@app.get("/add/")
def add_book_page(request: Request):
    return templates.TemplateResponse("add_book.html", {"request": request})

@app.post("/add/")
def add_book(title: str = Form(...), author: str = Form(...), description: str = Form(...), db: Session = Depends(get_db)):
    book_data = schemas.BookCreate(title=title, author=author, description=description)
    crud.create_book(db, book_data)
    return RedirectResponse("/", status_code=303)

@app.get("/edit/{book_id}")
def edit_book_page(book_id: int, request: Request, db: Session = Depends(get_db)):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return templates.TemplateResponse("edit_book.html", {"request": request, "book": book})

@app.post("/edit/{book_id}")
def update_book(book_id: int, title: str = Form(...), author: str = Form(...), description: str = Form(...), db: Session = Depends(get_db)):
    updated_book = schemas.BookCreate(title=title, author=author, description=description)
    crud.update_book(db, book_id, updated_book)
    return RedirectResponse("/", status_code=303)

@app.get("/delete/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    crud.delete_book(db, book_id)
    return RedirectResponse("/", status_code=303)
