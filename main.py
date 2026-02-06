import jinja2
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import psycopg2
import bcrypt
import uvicorn
from fastapi.staticfiles import StaticFiles


app = FastAPI()
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

connection = psycopg2.connect(
    host="localhost",
    database="login", 
    user="postgres",
    password="MH2012"
)
cursor = connection.cursor()

create_table = '''
    CREATE TABLE IF NOT EXISTS users(
        id SERIAL PRIMARY KEY,
        username TEXT NOT NULL,
        mail TEXT NOT NULL,
        password BYTEA NOT NULL,
        age INTEGER NOT NULL,
        country TEXT NOT NULL,
        create_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
'''
cursor.execute(create_table)
connection.commit()

@app.get("/", response_class=HTMLResponse)
def page(request: Request):
    return templates.TemplateResponse("signin.html", {"request": request})

@app.get("/api/signup", response_class=HTMLResponse)
def page2(request: Request):
    return templates.TemplateResponse("signup.html", {"request": request})

@app.post("/api/signin")
def signin(mail: str = Form(...), password: str = Form(...)):
    email = mail
    password = password.encode()

    select = '''
        SELECT * FROM users WHERE mail = (%s);
    '''
    cursor.execute(select, (email,))
    connection.commit()
    user = cursor.fetchone()

    if user:
        db_password = bytes(user[3])
        if bcrypt.checkpw(password, db_password):
            return {"succes": True, "message": "Welcome To Your account"}
        else:
            return {"succes": False, "message": "User not found"}

@app.post("/api/signup")
def signup(username: str = Form(...), mail: str = Form(...), password: str = Form(...), age: int = Form(...), country: str = Form(...)):
    password = password.encode()

    password_hashed = bcrypt.hashpw(password, bcrypt.gensalt(rounds=12))

    select = '''
        SELECT * FROM users;
    '''
    cursor.execute(select)
    connection.commit()
    users = cursor.fetchall()

    for user in users:
        if username == user[1] or mail == user[2]:
            return {"succes": False, "message": "There is already a registration with these details"}
    insert = '''
        INSERT INTO users (username, mail, password, age, country) VALUES (%s, %s, %s, %s, %s);
    '''
    cursor.execute(insert, (username, mail, password_hashed, age, country,))
    connection.commit()
    return {"succes": True, "message": "Welcome To Your new account"}
    
uvicorn.run(app, host="127.0.0.1", port=8000)