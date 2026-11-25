# KapeCheck: Coffee Bean Identification and Defect Classification System

A web and mobile system that uses image processing and a CNN (transfer learning) to identify coffee bean type (Arabica or Robusta) and classify defect condition (Normal, Broken, Discolored, Insect-Damaged) from a photo of a single green coffee bean. Each prediction comes with a confidence value and is saved to the user's history and dashboard.

Results are predictions, not a certified grading. Course project for IT 110 (Web Systems and Technologies), CSU Cabadbaran.

## Tech Stack

**Frontend**

- Flutter (Web + Android), Dart

**Backend**

- FastAPI (Python 3.12)
- PostgreSQL (via SQLAlchemy + asyncpg)
- Authentication: `fastapi-users` (JWT)

**Image Processing / Machine Learning**

- OpenCV (decode, paper-colour normalization, bean cropping, resize to 224x224, ImageNet normalization)
- PyTorch / torchvision (MobileNetV2 transfer learning: a bean-type classifier, a defect classifier, and a small "is this a bean?" check)

## Project Structure

```
KapeCheck_Project/
├── backend/       FastAPI application, database models, auth, image classification endpoint
├── frontend/      Flutter client (login, register, classify, dashboard, history, report a problem)
├── ml/            Training and evaluation scripts (training images are not included)
│   └── models/    Trained weights loaded by the backend
├── database/      SQL seed scripts / migration notes
└── docs/          Architecture diagrams, methodology plan, and other course deliverables
```

The backend loads these files from `ml/models/` at startup:

| File               | Purpose                                                                                           |
| ------------------ | ------------------------------------------------------------------------------------------------- |
| `bean_type_v5.pth` | Arabica vs Robusta                                                                                |
| `defect_v4.pth`    | Normal, Broken, Discolored, Insect-Damaged (both species)                                         |
| `bean_gate.pt`     | "is this a coffee bean at all?" check (if missing, the check is skipped and a warning is printed) |

Each upload goes through `backend/bean_prep.py` first: the paper colour is normalized, the bean is cropped, and the same steps used for the training images are applied. A photo with no bean, or one the gate does not accept, returns the message "No coffee bean detected".

## Requirements

- Python 3.12
- PostgreSQL (18 was used)
- Flutter 3.47 / Dart 3.13
- ngrok (only to reach the backend from a phone or another network)
- Google Chrome (web client) or an Android phone with USB debugging

## How to Run

### 1. Clone

```
git clone -b backend-prep https://github.com/matthewambray/kapecheck.git
cd kapecheck
```

### 2. Database

Create an empty PostgreSQL database named `kapecheck_db` (pgAdmin or `psql`):

```
CREATE DATABASE kapecheck_db;
```

The backend creates the tables itself on first start (step 3). The reference rows (bean types and defect categories) are added afterwards with `database/seed.sql`.

### 3. Backend

```
cd backend
python -m venv venv
venv\Scripts\activate            (Windows)
source venv/bin/activate         (macOS / Linux)

pip install -r requirements.txt
```

If `torch` fails to install, use:

```
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
```

Create `backend/.env` from the template and put your own PostgreSQL password in it. Never commit `.env`.

```
copy .env.example .env           (Windows)
cp .env.example .env             (macOS / Linux)
```

Start the server from the `backend` folder:

```
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The log must print "Loaded bean type model (v5)" and the defect model line. Open `http://localhost:8000/docs` to confirm it is running.

**First run only:** with the server started once (so the tables exist), add the reference rows. In pgAdmin's Query Tool on `kapecheck_db`, run the contents of `database/seed.sql`, or:

```
psql -U postgres -d kapecheck_db -f ../database/seed.sql
```

Do this before the first classification. Without these rows the classify endpoint cannot save a result.

| Method | Path              | Purpose                                             |
| ------ | ----------------- | --------------------------------------------------- |
| POST   | `/auth/register`  | create an account                                   |
| POST   | `/auth/jwt/login` | log in (form fields `username` = email, `password`) |
| POST   | `/api/classify`   | upload a bean image, get bean type and defect       |
| GET    | `/api/history`    | the user's past classifications                     |
| GET    | `/api/dashboard`  | totals, defect distribution, recent analyses        |

If photo upload fails with a path error, create the folder `backend/uploads`.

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

| Problem                                    | Fix                                                                                                                                                  |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| Login or sign-up does nothing on the phone | `baseUrl` holds an old ngrok address. Restart ngrok, update `baseUrl`, rebuild the app.                                                              |
| Backend fails with a missing `.pth` file   | Check that `ml/models/bean_type_v5.pth` and `ml/models/defect_v4.pth` exist. They are ignored by `.gitignore`, so they were added with `git add -f`. |
| "No coffee bean detected"                  | Use one bean, centred, on a plain light surface in even light. A bean touching the photo edge is not accepted.                                       |
| "The defect result is uncertain"           | The model was below 45% sure. Retake the photo (better light, closer, bean centred).                                                                 |
| Database connection error                  | Check `backend/.env` and that PostgreSQL is running.                                                                                                 |
| `pip` is not recognized                    | Activate the virtual environment first, or use `python -m pip`.                                                                                      |
| No camera button                           | It shows only on Android, iOS and mobile browsers. Use **Choose image** on a PC.                                                                     |

## Model Results

All models were trained on the team's own phone photos (639 images: Arabica 244, Robusta 395). Splits are block-wise (blocks of 6 consecutive photos, so near-identical shots of the same bean never fall in different splits), 70/15/15, with early stopping on validation loss.

**Held-out test set**

| Model                          | Test images | Accuracy | Notes                                                                                                              |
| ------------------------------ | ----------- | -------- | ------------------------------------------------------------------------------------------------------------------ |
| Bean type (Arabica vs Robusta) | 95          | 100%     | Photos from one capture session, so real-world accuracy is lower.                                                  |
| Defect (both species)          | 90          | 94.4%    | Robusta 57/58 (98.3%). Arabica 28/32 (87.5%), but only 8 Arabica defect test images and no Arabica Insect-Damaged. |

**5-fold stratified, block-wise cross-validation** (more reliable than a single small test set)

| Model     | Pooled accuracy | Mean ± std across folds |
| --------- | --------------- | ----------------------- |
| Bean type | 97.7%           | 97.6 ± 2.4%             |
| Defect    | 91.5%           | 91.6 ± 4.1%             |

Defect recall per class: Normal 97.2%, Discolored 88.2%, Broken 85.6%, Insect-Damaged 68.4%. The most common error is Insect-Damaged confused with Broken, which look similar in a photo.

**Fresh-photo check:** on 11 additional Insect-Damaged photos taken after training, 8 were classified correctly.

## Known Limitations

- The training photos were taken in a small number of sessions with one phone. Accuracy on other photos can be lower. Confidence is how sure the model is, not how likely it is to be correct.
- Arabica defect data is small (14 Discolored and 12 Insect-Damaged photos), so Arabica defect results are indicative only.
- Insect-Damaged is the weakest class (about 68% recall). Small bore holes can be too small to see at 224 x 224 pixels.
- The "is this a bean?" check was tested on a limited set of non-bean photos. Very dark or burnt beans score lowest, and lookalikes (a stone, a pill) may pass.
- Use one bean per photo on a plain light surface. Beans on busy backgrounds are refused.
- The image dataset is not part of this repository.

## Team

- Ambray, Ralph Matthew
- Villarubia, Angelica
- Ortiz, Ashley Joy
