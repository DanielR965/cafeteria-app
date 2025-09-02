from fastapi import FastAPI
import psycopg2
from datetime import date
from twilio.rest import Client
import os

app = FastAPI()

conn = psycopg2.connect(
    dbname="cafeteria",
    user="danielroldan",
    password = os.getenv("DB_PASSWORD"),
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
twilio_number = os.getenv("TWILIO_NUMBER")
client = Client(account_sid, auth_token)


@app.get("/")
def home():
    return {"message" : "Hello, Cafeteria API is running "}

@app.get("/menu/today")
def get_today_menu():
    cursor.execute("SELECT date, item FROM menus ORDER BY date DESC LIMIT 10;")
    rows = cursor.fetchall()
    return {"menus": [{"date": str(r[0]), "item": r[1]} for r in rows]}


@app.get("/users/{preference}")
def get_users_by_prefernce(preference: str):
    cursor.execute("SELECT phone_number FROM users WHERE preferences = %s", (preference,))
    rows = cursor.fetchall()
    return {"preference": preference, "users": [row[0] for row in rows]}

@app.get("/send-test-sms/{to_number}")
def send_test_sms(to_number: str):
    body = "Hello from the Cafeteria App! This is a test message."
    message = client.messages.create(
        body=body,
        from_=twilio_number,
        to=to_number
    )
    return {"status": "sent", "sid": message.sid, "to": to_number}