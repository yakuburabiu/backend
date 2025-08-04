from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from database import SessionLocal, engine
import models
import os
import shutil
import datetime

models.Base.metadata.create_all(bind=engine)
app = FastAPI()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- USERS ---
@app.post("/signup")
def signup(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    phone: str = Form(...),
    db: Session = Depends(get_db)):
    username = f"faidahyouthmovementofficial{str(db.query(models.User).count()+1).zfill(5)}"
    if db.query(models.User).filter(models.User.email == email).first():
        raise HTTPException(status_code=409, detail="Email exists")
    hashed = pwd_context.hash(password)
    user = models.User(username=username, name=name, email=email, password=hashed, phone=phone)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "username": user.username, "email": user.email, "is_admin": user.is_admin, "name": user.name, "phone": user.phone}

@app.post("/login")
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not pwd_context.verify(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"id": user.id, "username": user.username, "email": user.email, "is_admin": user.is_admin, "name": user.name, "phone": user.phone}

@app.get("/profile/{user_id}")
def get_profile(user_id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {"id": user.id, "username": user.username, "email": user.email, "name": user.name, "phone": user.phone, "avatar_path": user.avatar_path}

@app.post("/profile/update")
def update_profile(
    user_id: int = Form(...),
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.name = name
    user.email = email
    user.phone = phone
    db.commit()
    return {"success": True}

@app.post("/profile/avatar")
def upload_avatar(user_id: int = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    ext = os.path.splitext(file.filename)[1]
    filename = f"avatar_{user_id}_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
    filepath = os.path.join("uploads", filename)
    os.makedirs("uploads", exist_ok=True)
    with open(filepath, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    user.avatar_path = filepath
    db.commit()
    return {"avatar_path": filepath}

# --- EVENTS ---
@app.get("/events")
def get_events(db: Session = Depends(get_db)):
    events = db.query(models.Event).all()
    return [
        {
            "id": e.id, "title": e.title, "description": e.description,
            "date_gregorian": e.date_gregorian, "date_hijri": e.date_hijri,
            "time": e.time, "photo_path": e.photo_path
        } for e in events
    ]

@app.post("/events")
def add_event(
    title: str = Form(...),
    description: str = Form(...),
    date_gregorian: str = Form(...),
    date_hijri: str = Form(...),
    time: str = Form(...),
    file: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    photo_path = None
    if file:
        ext = os.path.splitext(file.filename)[1]
        filename = f"event_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        photo_path = os.path.join("uploads", filename)
        os.makedirs("uploads", exist_ok=True)
        with open(photo_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    event = models.Event(
        title=title, description=description, date_gregorian=date_gregorian,
        date_hijri=date_hijri, time=time, photo_path=photo_path
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return {"id": event.id}

# --- LECTURES ---
@app.get("/lectures")
def get_lectures(db: Session = Depends(get_db)):
    lectures = db.query(models.Lecture).all()
    return [
        {
            "id": l.id, "title": l.title, "description": l.description,
            "photo_path": l.photo_path, "docx_path": l.docx_path, "created_at": l.created_at
        } for l in lectures
    ]

@app.post("/lectures")
def add_lecture(
    title: str = Form(...),
    description: str = Form(...),
    file_photo: UploadFile = File(None),
    file_docx: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    photo_path = None
    docx_path = None
    if file_photo:
        ext = os.path.splitext(file_photo.filename)[1]
        filename = f"lecture_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        photo_path = os.path.join("uploads", filename)
        os.makedirs("uploads", exist_ok=True)
        with open(photo_path, "wb") as buffer:
            shutil.copyfileobj(file_photo.file, buffer)
    if file_docx:
        ext = os.path.splitext(file_docx.filename)[1]
        filename = f"lecture_doc_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        docx_path = os.path.join("uploads", filename)
        with open(docx_path, "wb") as buffer:
            shutil.copyfileobj(file_docx.file, buffer)
    lecture = models.Lecture(
        title=title, description=description, photo_path=photo_path, docx_path=docx_path
    )
    db.add(lecture)
    db.commit()
    db.refresh(lecture)
    return {"id": lecture.id}

# --- NOTIFICATIONS ---
@app.get("/notifications")
def get_notifications(db: Session = Depends(get_db)):
    notifs = db.query(models.Notification).all()
    return [
        {
            "id": n.id, "message": n.message, "photo_path": n.photo_path,
            "created_at": n.created_at, "pinned": n.pinned
        } for n in notifs
    ]

@app.post("/notifications")
def add_notification(
    message: str = Form(...),
    pinned: bool = Form(False),
    file: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    photo_path = None
    if file:
        ext = os.path.splitext(file.filename)[1]
        filename = f"notif_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
        photo_path = os.path.join("uploads", filename)
        os.makedirs("uploads", exist_ok=True)
        with open(photo_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    notif = models.Notification(
        message=message, photo_path=photo_path, pinned=pinned
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return {"id": notif.id}

# --- LIVE VIDEOS ---
@app.get("/live_videos")
def get_live_videos(db: Session = Depends(get_db)):
    vids = db.query(models.LiveVideo).all()
    return [
        {
            "id": v.id, "title": v.title, "video_path": v.video_path, "created_at": v.created_at
        } for v in vids
    ]

@app.post("/live_videos")
def add_live_video(
    title: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    ext = os.path.splitext(file.filename)[1]
    filename = f"live_{datetime.datetime.utcnow().strftime('%Y%m%d%H%M%S')}{ext}"
    video_path = os.path.join("uploads", filename)
    os.makedirs("uploads", exist_ok=True)
    with open(video_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    video = models.LiveVideo(title=title, video_path=video_path)
    db.add(video)
    db.commit()
    db.refresh(video)
    return {"id": video.id}

# --- DIRECT MESSAGES ---
@app.get("/messages/{user_id}")
def get_messages(user_id: int, db: Session = Depends(get_db)):
    messages = db.query(models.DirectMessage).filter(
        (models.DirectMessage.sender_id == user_id) |
        (models.DirectMessage.receiver_id == user_id)
    ).all()
    return [
        {
            "id": m.id, "sender_id": m.sender_id, "receiver_id": m.receiver_id,
            "content": m.content, "sent_at": m.sent_at
        } for m in messages
    ]

@app.post("/messages")
def send_message(
    sender_id: int = Form(...),
    receiver_id: int = Form(...),
    content: str = Form(...),
    db: Session = Depends(get_db)
):
    msg = models.DirectMessage(
        sender_id=sender_id, receiver_id=receiver_id, content=content
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return {"id": msg.id}

@app.get("/")
def root():
    return {"message": "Faidah Youth Movement API"}