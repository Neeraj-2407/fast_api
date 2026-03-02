"""
usage :

windows : 

curl -X POST "http://127.0.0.1:8000/send-email" ^
-H "Content-Type: application/json" ^     
-d "{\"subject\":\"Test Mail\",\"message\":\"Hello from curl\",\"email\":\"receiver@gmail.com\",\"cc\":\"someone@gmail.com\"}"

linux :

curl -X POST http://127.0.0.1:8000/send-email \
-H "Content-Type: application/json" \
-d '{
  "subject": "Test Mail",
  "message": "Hello from curl",
  "email": "receiver@gmail.com",
  "cc": "someone@gmail.com"
}'

"""

import os
import smtplib
import logging
from email.message import EmailMessage
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from dotenv import load_dotenv
from typing import Optional
import uvicorn

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
    raise ValueError("Email credentials not loaded from .env")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()
app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    logger.info("Home endpoint hit")
    return {"status": "running"}


class EmailRequest(BaseModel):
    subject: str
    message: str
    email: EmailStr
    cc: Optional[EmailStr] = None


@app.post("/send-email")
def send_email(request: EmailRequest):
    msg = EmailMessage()
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = request.email
    msg["Subject"] = request.subject

    recipients = [request.email]

    if request.cc:
        msg["Cc"] = request.cc
        recipients.append(request.cc)

    msg.set_content(request.message)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg, to_addrs=recipients)

        logger.info("Email sent successfully!")
        return {"message": "Email sent successfully"}

    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


#  Add this at the end
if __name__ == "__main__":
    uvicorn.run("api1:app", host="127.0.0.1", port=8001, reload=True)