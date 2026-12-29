# Plagiarism Detection System

A web-based application that compares two documents and measures their textual similarity using TF-IDF Vectorization** and Cosine Similarity.

## Overview

The Plagiarism Detection System helps users identify textual similarities between two uploaded documents. It extracts and preprocesses document text, converts it into numerical vectors, and calculates a similarity score.

The application also provides user authentication and stores previous comparison results using SQLite.
## Application Screenshots

### 1. Login Page
![Login Page](screenshots/login.png)

### 2. Document Upload Page
![Document Upload](screenshots/upload.png)

### 3. Similarity Result Page
![Similarity Result](screenshots/result.png)

## Features

- User registration and login
- CAPTCHA verification
- Upload and compare PDF and TXT documents
- Text similarity analysis using TF-IDF
- Cosine Similarity calculation
- Similarity percentage display
- Comparison history stored in SQLite
- User-friendly web interface

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| HTML and CSS | Frontend design |
| Scikit-learn | TF-IDF and similarity calculation |
| SQLite | Database management |
| PyPDF | PDF text extraction |

## How It Works

1. User logs into the application.
2. User uploads two documents.
3. The application extracts and preprocesses the text.
4. TF-IDF converts text into numerical vectors.
5. Cosine Similarity calculates the similarity between documents.
6. The similarity result is displayed.
7. The comparison is stored in the database.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Geeta-patel/Plagiarism-Detection-System.git
```

### 2. Open the project folder

```bash
cd Plagiarism-Detection-System
```

### 3. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install dependencies

```bash
python3 -m pip install flask scikit-learn pypdf
```

### 5. Run the application

```bash
python3 app.py
```

Open the local URL displayed in your terminal in a web browser.

## Project Structure

```text
Plagiarism-Detection-System/
├── app.py
├── clear_history.py
├── README.md
├── static/
├── templates/
└── uploads/
```

## Future Improvements

- Semantic similarity using transformer-based models
- OCR support for scanned documents
- Comparison of multiple documents
- Improved plagiarism reports
- Better document analysis and visualization

## Project Purpose

This project was developed as an academic learning project to understand web development, Natural Language Processing concepts, text similarity algorithms, and database integration.
