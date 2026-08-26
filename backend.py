from typing import Optional, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import database
import re

app = FastAPI(title="Розумна Медіатека — Розширений REST API з Авторизацією")

class UserAuthSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, description="Ім'я користувача")
    password: str = Field(..., min_length=4, description="Сирий пароль для хешування")

class LibraryAddSchema(BaseModel):
    user_id: int = Field(default=1, description="ID користувача")
    title: str = Field(..., min_length=1)
    creator: str = Field(..., min_length=1)
    media_type: str = Field(..., description="'Музика', 'Анімаційні проєкти' або 'Книги'")
    status: str = Field(..., description="Динамічний статус від категорії")
    rating: int = Field(default=5, ge=1, le=10)
    progress: int = Field(default=0, ge=0)
    review: Optional[str] = ""

class LibraryUpdateSchema(BaseModel):
    user_id: int = Field(default=1)
    status: str
    rating: int = Field(..., ge=1, le=10)
    progress: int = Field(..., ge=0)
    review: Optional[str] = ""

class ChatQuerySchema(BaseModel):
    user_id: int = Field(default=1)
    prompt: str

class UserAuthSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., description="Електронна пошта користувача")
    password: str = Field(..., min_length=4)

class UserLoginSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4)

@app.post("/auth/register")
def register_endpoint(user: UserAuthSchema):
    
    if "@" not in user.email or "." not in user.email:
        raise HTTPException(status_code=400, detail="Некоректний формат електронної пошти!")

    status = database.db_register_user(user.username, user.email, user.password)
    
    if status == "username_exists":
        raise HTTPException(status_code=400, detail="Цей юзернейм вже зайнятий! Придумайте інший.")
    elif status == "email_exists":
        raise HTTPException(status_code=400, detail="Користувач з такою поштою вже зареєстрований!")
    elif status == "exists":
        raise HTTPException(status_code=400, detail="Юзернейм або пошта вже використовуються.")
        
    return {"status": "success", "message": "Реєстрація успішна! Тепер ви можете увійти."}

@app.post("/auth/login")
def login_endpoint(user: UserLoginSchema): 
    user_id = database.db_authenticate_user(user.username, user.password)
    if not user_id:
        raise HTTPException(status_code=401, detail="Неправильне ім'я користувача або пароль.")
    return {"status": "success", "user_id": user_id, "username": user.username}

@app.post("/library/add")
def add_to_library(item: LibraryAddSchema):
    success = database.db_add_to_library(
        user_id=item.user_id,
        title=item.title.strip(),
        creator=item.creator.strip(),
        media_type=item.media_type,
        status=item.status,
        rating=item.rating,
        progress=item.progress,
        review=item.review
    )
    if not success:
        raise HTTPException(status_code=400, detail="Цей твір вже є у вашій бібліотеці!")
    return {"status": "success", "message": f"«{item.title}» успішно додано у ваш список"}

@app.get("/library/get/{user_id}/{media_type}")
def get_user_library(
    user_id: int, 
    media_type: str, 
    status: Optional[str] = "Всі", 
    sort_by: Optional[str] = "updated_at"
):
    try:
        raw_data = database.db_get_user_library(
            user_id=user_id, 
            media_type=media_type, 
            status_filter=status, 
            sort_by=sort_by
        )
        
        formatted_list = []
        for row in raw_data:
            formatted_list.append({
                "title": row[0],
                "creator": row[1],
                "status": row[2],
                "rating": row[3],
                "progress": row[4],
                "review": row[5],
                "ai_annotation": row[6],
                "created_at": row[7],
                "updated_at": row[8],
                "id": row[9] 
            })
        return formatted_list
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/library/update/{item_id}")
def update_library_item(item_id: int, item: LibraryUpdateSchema):
    try:
        database.db_update_library_item(
            item_id=item_id,
            user_id=item.user_id,
            status=item.status,
            rating=item.rating,
            progress=item.progress,
            review=item.review
        )
        return {"status": "success", "message": "Запис успішно оновлено"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/library/delete/{item_id}/{user_id}")
def delete_from_library(item_id: int, user_id: int):
    try:
        database.db_delete_from_library(item_id, user_id)
        return {"status": "success", "message": "Твір видалено з вашої бібліотеки"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
def chat_endpoint(query: ChatQuerySchema):
    user_text = query.prompt.replace("\\", "").strip().lower()
    greetings = ["привіт", "добрий день", "доброго дня", "привет", "hello", "hi", "ку"]
    
    if user_text in greetings:
        return {"response": "👋 Вітаю! Я твій персональний помічник медіатеки. Запитай мене про свої треки, аніме чи книги!"}

    target_category = None
    if any(w in user_text for w in ["пісн", "трек", "виконав", "гурт", "музик", "альбом", "слуха"]):
        target_category = "Музика"
    elif any(w in user_text for w in ["тайтл", "аніме", "мульт", "серіал", "фільм", "студі", "диви"]):
        target_category = "Анімаційні проєкти"
    elif any(w in user_text for w in ["книг", "автор", "роман", "чита", "сторін"]):
        target_category = "Книги"

    v_db = database.sync_vector_db(user_id=query.user_id)
    
    if not v_db:
        return {"response": "У медіатеці немає збігів за цим запитом."}

    search_results = v_db.similarity_search(query.prompt, k=40)
    
    docs_to_check = search_results
    if target_category:
        category_docs = [doc for doc in search_results if f"категорія: {target_category.lower()}" in doc.page_content.lower()]
        if category_docs:
            docs_to_check = category_docs

    digits = re.findall(r'\b\d+\b', user_text)
    target_rating = digits[0] if digits else None

    raw_words = re.findall(r'\b[а-яіїєґa-z]{3,}\b', user_text)
    stop_stems = ["який", "яка", "яке", "які", "трек", "пісн", "музи", "книг", "анім", "сері", "оцін", "має", "мені", "знай", "під", "час", "про", "від", "яку", "якого"]
    stems = [w[:4] for w in raw_words if not any(w.startswith(s) for s in stop_stems)]

    matched_docs = []

    if target_rating:
        for doc in docs_to_check:
            text_low = doc.page_content.lower()
            if f"оцінка: {target_rating}" in text_low or f"оцінка: {target_rating} з 10" in text_low or f"оцінка: {target_rating}/10" in text_low:
                if doc.page_content not in matched_docs:
                    matched_docs.append(doc.page_content)

    if not matched_docs and stems:
        scored = []
        for doc in docs_to_check:
            text_low = doc.page_content.lower()
            score = sum(1 for stem in stems if stem in text_low)
            if score > 0:
                scored.append((score, doc.page_content))
        
        if scored:
            scored.sort(key=lambda x: x[0], reverse=True)
            max_score = scored[0][0]       
            matched_docs = [item[1] for item in scored if item[0] == max_score]

    if not matched_docs:
        matched_docs = [docs_to_check[0].page_content]

    cards = []
    seen_titles = set()

    for doc_text in matched_docs:
        title_m = re.search(r"Назва:\s*['\"]?([^'.\n]+)['\"]?", doc_text)
        creator_m = re.search(r"(?:Виконавець|Автор|Студія):\s*([^.\n]+?)(?=\.\s*Статус|\.\s*Оцінка|$)", doc_text)
        rating_m = re.search(r"Оцінка:\s*(\d+)", doc_text)
        review_m = re.search(r"(?:Нотатки|Нотатка|Враження):\s*(.+)$", doc_text)

        title = title_m.group(1).strip() if title_m else ""
        creator = creator_m.group(1).strip() if creator_m else ""
        rating = rating_m.group(1).strip() if rating_m else "10"
        review = review_m.group(1).strip() if review_m else "Немає нотаток"

        if title.lower() in seen_titles:
            continue
        if title:
            seen_titles.add(title.lower())

        if "музика" in doc_text.lower():
            category_emoji = "🎵"
        elif "анімаці" in doc_text.lower():
            category_emoji = "🎬"
        else:
            category_emoji = "📖"

        if title:
            cards.append(f"{category_emoji} Знайдено: {title} від {creator}\n\n⭐ Оцінка: {rating}/10\n\n📝 Твій коментар: {review}")
        else:
            cards.append(f"{category_emoji} Знайдено:\n\n{doc_text}")

        if len(cards) >= 3:
            break

    return {"response": "\n\n---\n\n".join(cards)}