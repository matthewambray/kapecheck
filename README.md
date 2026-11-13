# KapeCheck: Coffee Bean Identification and Defect Classification System

A web and mobile system that uses image processing and a CNN (transfer learning) to identify coffee bean type (Arabica, Liberica, Robusta) and classify defect condition (Normal, Broken, Discolored, Insect-Damaged) from a photo of a single green coffee bean. Each prediction comes with a confidence value and is saved to the user's history and dashboard.

Results are predictions, not a certified grading. Course project for IT 110 (Web Systems and Technologies), CSU Cabadbaran.

## Tech Stack

**Frontend**
- Flutter (Web + Android), Dart

**Backend**
- FastAPI (Python 3.12)
- PostgreSQL (via SQLAlchemy + asyncpg)
- Authentication: `fastapi-users` (JWT)

**Image Processing / Machine Learning**
- OpenCV (decode, BGR to RGB, resize to 224x224, ImageNet normalization)
- PyTorch / torchvision (MobileNetV2 transfer learning, two classifiers: bean type and defect)

## Project Structure

```
KapeCheck_Project/
├── backend/       FastAPI application, database models, auth, image classification endpoint
├── frontend/      Flutter client (login, register, classify, dashboard, history, report a problem)
├── ml/models/     Trained weights loaded by the backend (*.pth)
├── database/      SQL seed scripts / migration notes
└── docs/          Architecture diagrams, methodology plan, and other course deliverables
```

The backend loads `ml/models/bean_type_model.pth` and `ml/models/defect_model.pth` at startup.

## Requirements

- Python 3.12
- PostgreSQL (18 was used)
- Flutter 3.47 / Dart 3.13
- ngrok (only to reach the backend from a phone or another network)
- Google Chrome (web client) or an Android phone with USB debugging

## How to Run

### 1. Clone

```
git clone https://github.com/matthewambray/kapecheck.git
cd kapecheck
```

### 2. Database

Create an empty PostgreSQL database, for example `kapecheck` (pgAdmin or `psql`):

```
CREATE DATABASE kapecheck;
```

The backend creates the tables on startup. If your copy does not, create them before the first sign-up.

### 3. Backend

```
cd backend
python -m venv venv
venv\Scripts\activate            (Windows)
source venv/bin/activate         (macOS / Linux)

pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
```

Create `backend/.env` from the template and fill in your own values (database URL with your user and password, and a secret key). Never commit `.env`.

```
copy .env.example .env           (Windows)
cp .env.example .env             (macOS / Linux)
```

Start the server from the `backend` folder:

```
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000/docs` to confirm it is running.

| Method | Path | Purpose |
|---|---|---|
| POST | `/auth/register` | create an account |
| POST | `/auth/jwt/login` | log in (form fields `username` = email, `password`) |
| POST | `/api/classify` | upload a bean image, get bean type and defect |
| GET | `/api/history` | the user's past classifications |
| GET | `/api/dashboard` | totals, defect distribution, recent analyses |

### 4. Point the app at the backend

The app reads the backend address from `frontend/lib/constants/api_constants.dart` (`baseUrl`).

- Web client on the same PC: `http://localhost:8000`
- Phone or another network: run `ngrok http 8000` in a second terminal, then paste the `https://....ngrok-free.dev` address it prints into `baseUrl`. The address changes every time ngrok restarts, so update it each session.

### 5. Frontend

```
cd frontend
flutter pub get
flutter run -d chrome            (web)
flutter run                      (Android phone connected)
flutter build apk                (installable APK)
```

The APK is written to `frontend/build/app/outputs/flutter-apk/app-release.apk`.

### 6. Using the app

1. Sign up, then log in.
2. Open **Classify Bean**, take a photo or choose an image (JPG or PNG), then press **Analyze bean**.
3. Read the bean type, defect condition and confidence bars.
4. **Dashboard** and **History** show everything you have classified. **Report a Problem** sends feedback.

For the best results, photograph one bean on a plain light background in even lighting.

## Troubleshooting

| Problem | Fix |
|---|---|
| Login or sign-up does nothing on the phone | `baseUrl` holds an old ngrok address. Restart ngrok, update `baseUrl`, rebuild the app. |
| Backend fails with a missing `.pth` file | Check that `ml/models/bean_type_model.pth` and `ml/models/defect_model.pth` exist. |
| Database connection error | Check `backend/.env` and that PostgreSQL is running. |
| `pip` is not recognized | Activate the virtual environment first, or use `python -m pip`. |
| No camera button | It shows only on Android, iOS and mobile browsers. Use **Choose image** on a PC. |

## Known Limitations

- The models were trained on a small dataset. The defect model was trained on Robusta photos taken in one setting, and the bean-type model does not yet generalize well to new photos. Accuracy on other photos can be much lower than on the training images.
- A closed-set classifier always picks one of its classes, so a photo that is not a coffee bean still gets a result. Treat low confidence with caution.
- Training scripts and the image dataset are not part of this repository.

## Team
- Ambray, Ralph Matthew
- Villarubia, Angelica
- Ortiz, Ashley Joy
