# KapeCheck: Coffee Bean Identification and Defect Classification System

A web and mobile system that uses image processing and a CNN (transfer learning) to identify coffee bean type and classify defect condition — Normal, Broken, Discolored, or Insect-Damaged — from an uploaded photo.

This project is prep work for a future capstone (IT 110 – Web Systems and Technologies).

## Tech Stack

**Frontend**
- Flutter (Web + Mobile)
- Dart

**Backend**
- FastAPI (Python)
- PostgreSQL (via SQLAlchemy)
- Authentication: `fastapi-users` (JWT)

**Image Processing / Machine Learning**
- OpenCV (preprocessing)
- PyTorch / torchvision (CNN, transfer learning with MobileNetV2)

## Project Structure

```
KapeCheck_Project/
├── backend/       FastAPI application, database models, auth, image classification endpoint
├── frontend/      Flutter client (Login, Register, and future Upload/Result/History screens)
├── database/      SQL seed scripts / migration notes
└── docs/          Architecture diagrams, methodology plan, and other course deliverables
```

## Getting Started

### Backend
```
cd backend
python -m venv venv
venv\Scripts\activate        (Windows)
pip install -r requirements.txt
uvicorn main:app --reload
```
Create a `.env` file in `backend/` with your own `DATABASE_URL` (see `.env.example`).

### Frontend
```
cd frontend
flutter pub get
flutter run -d chrome
```

## Team
- Ambray, Ralph Matthew
- Villarubia, Angelica
- Ortiz, Ashley Joy

## Status
Backend auth, database, and image upload pipeline are complete and tested. CNN model training is in progress — the classification endpoint currently returns placeholder results until the trained model is integrated.
