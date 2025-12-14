\# Autonomous Claims Processing Agent



\## Overview

This project implements an Autonomous Insurance Claims Processing Agent using FastAPI.

The system processes First Notice of Loss (FNOL) documents, extracts key claim details,

validates mandatory fields, and routes claims based on predefined business rules.



\## Features

\- FNOL document upload (TXT and PDF)

\- Automatic field extraction

\- Mandatory field validation

\- Rule-based claim routing

\- Explainable decision output

\- Dockerized deployment

\- Swagger UI for testing



\## Tech Stack

\- Python

\- FastAPI

\- Docker

\- pdfplumber



\## Project Structure

autonomous-claims-agent/

├── app/

│ └── main.py

├── sample\_docs/

│ └── fnol.txt

├── tests/

├── Dockerfile

├── requirements.txt

└── README.md

