import os
import secrets

from flask import Flask, flash, redirect, render_template, request
from flask_mail import Mail, Message

app = Flask(__name__)
# Set SECRET_KEY in the hosting environment (e.g. Render) for stable sessions.
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)

# Mail config — credentials come from environment variables, never from code.
# On Render set: MAIL_USERNAME, MAIL_PASSWORD (Gmail app password),
# and optionally CONTACT_EMAIL (defaults to MAIL_USERNAME).
mail_username = os.environ.get("MAIL_USERNAME")
app.config.update(
    MAIL_SERVER=os.environ.get("MAIL_SERVER", "smtp.gmail.com"),
    MAIL_PORT=int(os.environ.get("MAIL_PORT", "587")),
    MAIL_USE_TLS=os.environ.get("MAIL_USE_TLS", "true").lower() == "true",
    MAIL_USERNAME=mail_username,
    MAIL_PASSWORD=os.environ.get("MAIL_PASSWORD"),
    MAIL_DEFAULT_SENDER=os.environ.get("MAIL_DEFAULT_SENDER", mail_username),
)

mail = Mail(app)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/contact", methods=["POST"])
def contact():
    name = request.form["name"]
    email = request.form["email"]
    message = request.form["message"]

    recipient = os.environ.get("CONTACT_EMAIL") or mail_username
    if not recipient or not app.config["MAIL_PASSWORD"]:
        flash("Contact form is not configured yet. Please email viswadesikan@outlook.com directly.")
        return redirect("/#contact")

    admin_msg = Message(
        subject=f"New Message from {name}",
        recipients=[recipient],
        body=f"From: {name} <{email}>\n\nMessage:\n{message}",
    )
    user_msg = Message(
        subject="Thank You for Contacting Me!",
        recipients=[email],
        body=(
            f"Hi {name},\n\nThank you for reaching out! I've received your message:\n\n"
            f'"{message}"\n\nI will get back to you shortly.\n\n- Viswa Desikan'
        ),
    )

    try:
        mail.send(admin_msg)
        mail.send(user_msg)
        flash("Message sent successfully! ✅")
    except Exception:
        flash("Could not send your message. Please email viswadesikan@outlook.com directly. ❌")

    return redirect("/#contact")


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
