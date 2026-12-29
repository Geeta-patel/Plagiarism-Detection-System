Plagiarism Detection System
A web-based application that compares two documents and measures their textual similarity using TF-IDF Vectorization and Cosine Similarity.
Overview
The Plagiarism Detection System helps users identify similarities between two uploaded documents. It processes document text, converts it into numerical vectors and calculates a similarity score.
The application also provides user authentication and stores previous comparison results using SQLite.
Features
User registration and login.
CAPTCHA verification.
Upload and compare PDF and TXT documents.
Text similarity analysis using TF-IDF.
Cosine Similarity calculation.
Similarity percentage display.
Comparison history stored in SQLite.
Simple and user-friendly web interface.
Technologies Used
Technology	Purpose
Python	Backend programming
Flask	Web framework
HTML and CSS	Frontend design
Scikit-learn	TF-IDF and similarity calculation
SQLite	Database management
pypdf	PDF text extraction
How It Works
1.User logs into the application.
2.User uploads two documents.
3.The application extracts and preprocesses the text.
4.TF-IDF converts text into numerical vectors.
5.Cosine Similarity calculates the similarity between the documents.
6.The similarity result is displayed.
7.The comparison is stored in the database.
Installation and Setup
1. Clone the repository
git clone YOUR_GITHUB_REPOSITORY_URL
2. Open the project folder
cd Plagiarism-Detection-System
3. Install dependencies
pip install flask scikit-learn pypdf
4. Run the application
python3 app.py
5. Open in your browser
Open the local URL displayed by Flask in the terminal.
Project Structure
Plagiarism-Detection-System/
│
├── app.py
├── app - Copy.py
├── clear_history.py
├── plagiarism.db
├── README.md
│
├── static/
├── templates/
└── uploads/
Future Improvements
Semantic similarity using transformer-based models.
OCR support for scanned documents.
Comparison of multiple documents.
Improved plagiarism reports.
Better document analysis and visualization.
Project Purpose
This project was developed as an academic learning project to understand web development, Natural Language Processing concepts, text similarity algorithms and database integration.
