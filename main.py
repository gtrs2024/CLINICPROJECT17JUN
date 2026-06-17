from fastapi import FastAPI, Depends, Form
from sqlalchemy.orm import Session
from auth import create_token

from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Request

from database import Base, engine, SessionLocal
from models import User, Appointment

app = FastAPI()
templates = Jinja2Templates(directory="templates")

Base.metadata.create_all(bind=engine)

# Database dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def home():
    return {"message": "Clinic Appointment System"}

@app.post("/register")
def register(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        return {"message": "Email already exists"}

    new_user = User(
        name=name,
        email=email,
        password=password
    )

    db.add(new_user)
    db.commit()

    return {"message": "User Registered Successfully"}

@app.post("/login")
def login(
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.email == email,
        User.password == password
    ).first()

    if not user:
        return {"message": "Invalid Email or Password"}

    token = create_token(user.email)

    return {
        "access_token": token
    }

@app.post("/book")
def book_appointment(
    patient_name: str = Form(...),
    doctor_name: str = Form(...),
    date: str = Form(...),
    time: str = Form(...),
    db: Session = Depends(get_db)
):

    existing = db.query(Appointment).filter(
        Appointment.doctor_name == doctor_name,
        Appointment.date == date,
        Appointment.time == time
    ).first()

    if existing:
        return {"message": "Slot already booked"}

    appointment = Appointment(
        patient_name=patient_name,
        doctor_name=doctor_name,
        date=date,
        time=time
    )

    db.add(appointment)
    db.commit()

    return {"message": "Appointment Booked"}

@app.get("/appointments")
def get_appointments(db: Session = Depends(get_db)):
    appointments = db.query(Appointment).all()

    return appointments

@app.delete("/appointments/{appointment_id}")
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        return {"message": "Appointment not found"}

    db.delete(appointment)
    db.commit()

    return {"message": "Appointment cancelled"}

@app.get("/register-page", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        "register.html",
        {"request": request}
    )


@app.get("/login-page", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {"request": request}
    )


@app.get("/book-page", response_class=HTMLResponse)
def book_page(request: Request):
    return templates.TemplateResponse(
        "book.html",
        {"request": request}
    )