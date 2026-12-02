💼 Employee & Payroll Management System

A full-stack Employee and Payroll Management System built with FastAPI, SQLAlchemy, and PostgreSQL on the backend, paired with an interactive Streamlit dashboard on the frontend for managing employee records, salary processing, and payroll operations.

🚀 Features

Employee Management (CRUD): Create, read, update, and delete employee profiles and details seamlessly.

Payroll Processing: Track salaries, calculate payouts, and manage payroll records efficiently.

Interactive Dashboard: User-friendly web interface built with Streamlit for real-time data visualization and management.

RESTful API: High-performance, auto-documented backend API powered by FastAPI and validated with Pydantic.

Persistent Storage: Reliable relational database integration using PostgreSQL and SQLAlchemy ORM.

🛠️ Tech Stack

Frontend: Streamlit, Python

Backend: FastAPI, Uvicorn, Pydantic

Database & ORM: PostgreSQL, SQLAlchemy

📂 Project Structure

employee-payroll-management/
├── Backend/
│   ├── crud.py          # Database CRUD operations
│   ├── database.py      # PostgreSQL database connection & session setup
│   ├── main.py          # FastAPI application and API endpoints
│   ├── models.py        # SQLAlchemy database models
│   └── schemas.py       # Pydantic data validation schemas
├── Frontend/
│   └── app.py           # Streamlit user interface
└── README.md


⚙️ Setup & Installation

1. Prerequisites

Ensure you have the following installed on your machine:

Python 3.9+

PostgreSQL

2. Clone the Repository

git clone https://github.com/your-username/employee-payroll-management.git
cd employee-payroll-management


3. Install Dependencies

Create a virtual environment and install the required Python packages:

python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

pip install fastapi uvicorn sqlalchemy psycopg2-binary pydantic streamlit requests


4. Configure PostgreSQL Database

Create a new database in PostgreSQL (e.g., payroll_db).

Update the database connection string in Backend/database.py with your PostgreSQL credentials:

SQLALCHEMY_DATABASE_URL = "postgresql://username:password@localhost:5432/payroll_db"


▶️ Running the Application

1. Start the Backend Server (FastAPI)

Navigate to the Backend directory and run Uvicorn:

cd Backend
uvicorn main:app --reload


The API will be available at http://127.0.0.1:8000

Interactive API documentation (Swagger UI) can be accessed at http://127.0.0.1:8000/docs

2. Start the Frontend Application (Streamlit)

Open a new terminal, navigate to the Frontend directory, and run Streamlit:

cd Frontend
streamlit run app.py


The dashboard will open automatically in your browser at http://localhost:8501

🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to check the issues page or submit a pull request.

📄 License

This project is open-source and available under the MIT License.
