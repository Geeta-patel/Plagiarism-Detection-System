import sqlite3
import random

from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash

from pypdf import PdfReader

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


app = Flask(__name__)

# Secret key for login sessions
app.secret_key = "plagiarism_project_secret_key"


# =========================================================
# DATABASE
# =========================================================

def create_database():

    conn = sqlite3.connect("plagiarism.db")
    cursor = conn.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Results table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            document1 TEXT,
            document2 TEXT,
            similarity REAL
        )
    """)

    # Add user_id if an older database does not have it
    try:
        cursor.execute(
            "ALTER TABLE results ADD COLUMN user_id INTEGER"
        )
    except sqlite3.OperationalError:
        pass

    # Add document1 if an older database does not have it
    try:
        cursor.execute(
            "ALTER TABLE results ADD COLUMN document1 TEXT"
        )
    except sqlite3.OperationalError:
        pass

    # Add document2 if an older database does not have it
    try:
        cursor.execute(
            "ALTER TABLE results ADD COLUMN document2 TEXT"
        )
    except sqlite3.OperationalError:
        pass

    conn.commit()
    conn.close()


create_database()


# =========================================================
# CAPTCHA
# =========================================================

def generate_captcha():

    number1 = random.randint(1, 9)
    number2 = random.randint(1, 9)

    session["captcha_answer"] = number1 + number2

    return f"{number1} + {number2} = ?"


# =========================================================
# LOGIN PAGE
# =========================================================

@app.route("/")
def login():

    captcha = generate_captcha()

    return render_template(
        "login.html",
        captcha=captcha
    )


# =========================================================
# REGISTER
# =========================================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # Check password confirmation
        if password != confirm_password:

            return render_template(
                "register.html",
                error="Passwords do not match"
            )

        conn = sqlite3.connect("plagiarism.db")
        cursor = conn.cursor()

        # Check whether email already exists
        cursor.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            conn.close()

            return render_template(
                "register.html",
                error="Email already registered"
            )

        # Hash password before storing it
        hashed_password = generate_password_hash(password)

        # Create account
        cursor.execute(
            """
            INSERT INTO users(name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, hashed_password)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("login"))

    return render_template("register.html")


# =========================================================
# LOGIN AUTHENTICATION
# =========================================================

@app.route("/authenticate", methods=["POST"])
def authenticate():

    email = request.form["email"]
    password = request.form["password"]
    captcha_answer = request.form["captcha_answer"]

    # -----------------------------------------------------
    # Check CAPTCHA
    # -----------------------------------------------------

    try:
        captcha_answer = int(captcha_answer)
    except ValueError:
        captcha_answer = -1

    if captcha_answer != session.get("captcha_answer"):

        captcha = generate_captcha()

        return render_template(
            "login.html",
            error="Invalid CAPTCHA",
            captcha=captcha
        )

    # -----------------------------------------------------
    # Find user
    # -----------------------------------------------------

    conn = sqlite3.connect("plagiarism.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, name, email, password
        FROM users
        WHERE email = ?
        """,
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    # User not found
    if user is None:

        captcha = generate_captcha()

        return render_template(
            "login.html",
            error="Invalid email or password",
            captcha=captcha
        )

    # -----------------------------------------------------
    # Check password
    # -----------------------------------------------------

    if not check_password_hash(user[3], password):

        captcha = generate_captcha()

        return render_template(
            "login.html",
            error="Invalid email or password",
            captcha=captcha
        )

    # -----------------------------------------------------
    # Create session
    # -----------------------------------------------------

    session["user_id"] = user[0]
    session["name"] = user[1]
    session["email"] = user[2]

    return redirect(url_for("dashboard"))


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    # User must be logged in
    if "user_id" not in session:

        return redirect(url_for("login"))

    return render_template(
        "index.html",
        name=session["name"],
        email=session["email"]
    )


# =========================================================
# TEXT EXTRACTION
# =========================================================

def extract_text(file):

    filename = file.filename.lower()

    # -----------------------------------------------------
    # PDF FILE
    # -----------------------------------------------------

    if filename.endswith(".pdf"):

        reader = PdfReader(file)

        text = ""

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        return text

    # -----------------------------------------------------
    # TXT FILE
    # -----------------------------------------------------

    elif filename.endswith(".txt"):

        return file.read().decode("utf-8")

    # -----------------------------------------------------
    # UNSUPPORTED FILE
    # -----------------------------------------------------

    else:

        return None


# =========================================================
# PLAGIARISM CHECK
# =========================================================

@app.route("/check", methods=["POST"])
def check():

    # User must be logged in
    if "user_id" not in session:

        return redirect(url_for("login"))

    # Get uploaded files
    file1 = request.files.get("file1")
    file2 = request.files.get("file2")

    # Check whether files were selected
    if not file1 or not file2:

        return render_template(
            "index.html",
            name=session["name"],
            email=session["email"],
            error="Please upload both documents."
        )

    # -----------------------------------------------------
    # Store document names
    # -----------------------------------------------------

    document1 = file1.filename.strip()
    document2 = file2.filename.strip()

    # -----------------------------------------------------
    # Extract text
    # -----------------------------------------------------

    text1 = extract_text(file1)
    text2 = extract_text(file2)

    # Check file type
    if text1 is None or text2 is None:

        return render_template(
            "index.html",
            name=session["name"],
            email=session["email"],
            error="Only PDF and TXT files are supported."
        )

    # Check empty documents
    if not text1.strip() or not text2.strip():

        return render_template(
            "index.html",
            name=session["name"],
            email=session["email"],
            error="One or both documents are empty."
        )

    # -----------------------------------------------------
    # TF-IDF
    # -----------------------------------------------------

    try:

        tfidf = TfidfVectorizer().fit_transform(
            [text1, text2]
        )

    except ValueError:

        return render_template(
            "index.html",
            name=session["name"],
            email=session["email"],
            error="The documents do not contain enough readable text."
        )

    # -----------------------------------------------------
    # COSINE SIMILARITY
    # -----------------------------------------------------

    similarity = cosine_similarity(
        tfidf[0:1],
        tfidf[1:2]
    )[0][0]

    # Convert similarity into percentage
    percentage = round(similarity * 100, 2)

    # -----------------------------------------------------
    # SAVE / UPDATE RESULT IN DATABASE
    # -----------------------------------------------------

    conn = sqlite3.connect("plagiarism.db")
    cursor = conn.cursor()

    # Check whether the same user has already
    # compared the same two documents
    cursor.execute(
        """
        SELECT id
        FROM results
        WHERE user_id = ?
        AND document1 = ?
        AND document2 = ?
        """,
        (
            session["user_id"],
            document1,
            document2
        )
    )

    existing_record = cursor.fetchone()

    # -----------------------------------------------------
    # EXISTING DOCUMENT PAIR
    # -----------------------------------------------------

    if existing_record:

        # Update the existing similarity percentage
        cursor.execute(
            """
            UPDATE results
            SET similarity = ?
            WHERE id = ?
            """,
            (
                percentage,
                existing_record[0]
            )
        )

    # -----------------------------------------------------
    # NEW DOCUMENT PAIR
    # -----------------------------------------------------

    else:

        # Create a new record
        cursor.execute(
            """
            INSERT INTO results(
                user_id,
                document1,
                document2,
                similarity
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                session["user_id"],
                document1,
                document2,
                percentage
            )
        )

    conn.commit()
    conn.close()

    # -----------------------------------------------------
    # SHOW RESULT
    # -----------------------------------------------------

    return render_template(
        "index.html",
        name=session["name"],
        email=session["email"],
        result=percentage
    )


# =========================================================
# HISTORY
# =========================================================

@app.route("/history")
def history():
    

    # User must be logged in
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("plagiarism.db")
    cursor = conn.cursor()

    # Get user's results from oldest to newest
    cursor.execute(
        """
        SELECT similarity
        FROM results
        WHERE user_id = ?
        ORDER BY id ASC
        """,
        (session["user_id"],)
    )

    results = cursor.fetchall()

    conn.close()

    # Number checks from oldest to newest
    records = []

    for index, result in enumerate(results, start=1):
        records.append((index, result[0]))

    return render_template(
        "history.html",
        records=records
    )

    

    


# =========================================================
# LOGOUT
# =========================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# =========================================================
# RUN FLASK APPLICATION
# =========================================================

if __name__ == "__main__":
    create_database()
    app.run(debug=True, port=5001)