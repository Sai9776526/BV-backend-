import os
from twilio.rest import Client

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
from_number = os.getenv("TWILIO_PHONE_NUMBER")

client = Client(account_sid, auth_token)

def send_sms_otp(phone: str, otp: str):
    client.messages.create(
        body=f"Your BeejVeda OTP is {otp}. Valid for 5 minutes.",
        from_=from_number,
        to=f"+91{phone}"   # change country code if needed
    )
