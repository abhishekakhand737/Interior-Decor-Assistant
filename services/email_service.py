import smtplib, time, streamlit as st
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from services import sheets
def html(title,body):
    return f"<div style='font-family:Georgia;max-width:560px;margin:auto;border:1px solid #d9c9a3'><div style='background:#2b2b2b;color:#c9a96e;padding:18px;text-align:center'><h2 style='margin:0'>INTERIOR DECOR</h2><small>Designing Spaces. Defining Lifestyles.</small></div><div style='padding:20px'><h3>{title}</h3>{body}</div></div>"
def _log(to,subject,status,err=""):
    try: sheets.add("Email_Logs",{"To":to,"Subject":subject,"Status":status,"Error":err})
    except Exception: pass
def send(to,subject,title,body):
    """Returns (ok, error). Never raises; logging problems never mark a sent mail as failed."""
    err=""
    for _ in range(2):
        try:
            m=MIMEMultipart("alternative");m["Subject"]=subject;m["From"]=st.secrets["GMAIL_EMAIL"];m["To"]=to
            m.attach(MIMEText(html(title,body),"html"))
            with smtplib.SMTP_SSL("smtp.gmail.com",465,timeout=20) as s:
                s.login(st.secrets["GMAIL_EMAIL"],st.secrets["GMAIL_APP_PASSWORD"]);s.send_message(m)
            _log(to,subject,"SENT");return True,""
        except Exception as e: err=f"{type(e).__name__}: {e}";time.sleep(2)
    _log(to,subject,"FAILED",err);return False,err
def notify(subject,title,body,customer):
    a=send(st.secrets["ADMIN_NOTIFICATION_EMAIL"],subject,title,body)
    c=send(customer,"We received your request - INTERIOR DECOR",title,"<p>Thank you! Our team will contact you shortly.</p>"+body)
    return a,c
