from flask import Flask, render_template, request, redirect, url_for, session, flash
import pyrebase
import os
from datetime import datetime

app = Flask(__name__)

app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-secret")

# Firebase configuration
firebaseConfig = {
    "apiKey": "AIzaSyBDvaxDjI798TyArhRxM2uoYgLkJ1E5MDk",
  "authDomain": "doom-cfbc4.firebaseapp.com",
  "projectId": "doom-cfbc4",
  "databaseURL":"https://doom-cfbc4-default-rtdb.firebaseio.com/",
  "storageBucket": "doom-cfbc4.firebasestorage.app",
  "messagingSenderId": "465357350355",
  "appId": "1:465357350355:web:d94c81e26b5c1c9f0c7b26",
  "measurementId": "G-4YQPFWRZ02"

}

# Initialize Firebase
firebase = pyrebase.initialize_app(firebaseConfig)

auth = firebase.auth()
db = firebase.database()


# Login page
@app.route("/")
def home1():
    return render_template("login_form.html")


# Register new user
@app.route("/register", methods=["POST"])
def register():

    email = request.form["email"]
    password = request.form["password"]
    username = request.form["username"]

    try:
        # Create Firebase account
        user = auth.create_user_with_email_and_password(
            email, password
        )

        uid = user["localId"]

        # Store user information in Realtime Database
        db.child("users").child(uid).set({
            "username": username,
            "email": email
        }, user["idToken"])

        flash("Registration successful! Please log in.")

    except Exception:
        flash("Registration failed. Check your details.")

    return redirect(url_for("dashboard1"))


# Login user
@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]
    password = request.form["password"]

    try:
        # Authenticate user
        user = auth.sign_in_with_email_and_password(
            email, password
        )

        session["user"] = user["localId"]

        return redirect(url_for("dashboard1"))

    except Exception:
        flash("Invalid email or password!")
        return redirect(url_for("home1"))


# Next page
@app.route("/page")
def dashboard1():

    if "user" not in session:
        return redirect(url_for("home1"))

    return render_template("page.html")


# Logout
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect(url_for("home1"))

@app.route("/page1", methods=["GET", "POST"])
def home2():

    if request.method == "POST":

        data = {
            "name": request.form.get("name"),
            "action": request.form.get("action"),
            "category": request.form.get("category"),
            "location": request.form.get("location"),
            "details": request.form.get("details"),
            "date": datetime.now().isoformat()
        }

        # Store data in Firebase
        db.child("eco_actions").push(data)

        return redirect("/page1")

    # Get stored data
    try:
        records = db.child("eco_actions").get().val()
    except Exception:
        records = None

    return render_template(
        "page.html",
        records=records
    )



if __name__ == "__main__":
    app.run(debug=True)
