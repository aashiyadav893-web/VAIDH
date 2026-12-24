VAIDH – Legal Intelligence Platform

VAIDH is an applied AI project developed as part of an internship project using the dataset and assessment materials provided by IIT Kanpur.

The project focuses on using artificial intelligence and natural language processing for legal document processing, information retrieval, claim verification and meeting intelligence.

% Project features

1. PDF document processing using PyMuPDF and Tesseract OCR.
2. English and Hindi text extraction.
3. Document upload, storage and version tracking.
4. Legal information retrieval using BM25 and dense embeddings.
5. Hybrid retrieval using Reciprocal Rank Fusion.
6. Legal entity extraction and claim verification.
7. Meeting intelligence using transformer-based NLP.
8. Evidence-based document analysis.
9. Evaluation and performance monitoring.

% Technologies used

Python, Streamlit, PyMuPDF, Tesseract OCR, FastEmbed, BM25, NetworkX, Hugging Face Transformers, PyTorch, Scikit-learn and NumPy.

%Project structure

VAIDH/
    app.py
    modules/
    data/
    outputs/
    requirements.txt
    .gitignore
    README.md

% Installation

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

Move into the project directory:

cd VAIDH

Create a virtual environment:

python -m venv .venv

Activate the environment on Windows:

.venv\Scripts\activate

Install the required packages:

pip install -r requirements.txt

Install Tesseract OCR separately and configure its executable path.

Run the application:

streamlit run app.py

% Evaluation

The project includes experiments covering OCR accuracy, entity extraction, claim verification, retrieval quality, meeting intelligence and system performance.

The reported results are based on the respective evaluation datasets and should be interpreted within their experimental scope.

% Limitations

VAIDH is an experimental legal intelligence platform designed to support document analysis and evidence retrieval. It does not replace qualified legal professionals or provide autonomous legal advice.

The current document-level access filtering is not a substitute for production-grade authentication and security.

% Acknowledgement

The project was developed using the internship dataset and assessment materials provided by IIT Kanpur.

% Author

Developed as an applied AI project focused on legal document intelligence and evidence-based information retrieval.