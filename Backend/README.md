## PASHU_PECHAN Backend (Flask)

Production-ready Flask backend integrating React frontend, AI model inference, and chatbot.

### Features
- JWT auth (Flask-JWT-Extended), password hashing (passlib[bcrypt])
- MongoDB (PyMongo) + GridFS for file storage
- Upload images, run prediction via in-process model, save history
- Chat endpoint integrated with existing Chatbot logic or proxy server
- CORS, rate limiting, simple login lockout
- Dockerfile, docker-compose for local dev
- Pytest tests

### Environment
Copy `.env.example` to `.env` (or use docker-compose env_file) and set:
- `MONGODB_URI` for MongoDB Atlas or local docker Mongo
- `JWT_SECRET_KEY`, `SECRET_KEY`
- `FRONTEND_ORIGINS`

### Local Development (without Docker)
1. Python 3.10+
2. `pip install -r Backend/requirements.txt`
3. `export FLASK_APP=Backend/wsgi.py` (Windows PowerShell: `$env:FLASK_APP='Backend/wsgi.py'`)
4. Set env vars (see `.env.example`) or use `python -m dotenv -f Backend/.env.example run -- python Backend/wsgi.py`
5. Run: `python Backend/wsgi.py`

### Docker
- Build and run: `docker compose up --build`
- Backend: `http://localhost:5000/api/health`
- MongoDB: `mongodb://localhost:27017`

### MongoDB Atlas
- Create a project and cluster
- Network Access: allow your IP or VPC peering
- Database Access: create user and password
- Get connection string and set `MONGODB_URI=mongodb+srv://<user>:<pass>@<cluster>/pashu_pechan?retryWrites=true&w=majority`

### Endpoints
- POST `/api/auth/register`
- POST `/api/auth/login`
- POST `/api/upload` (auth)
- POST `/api/predict` (multipart or `{fileId}` or `{url}`)
- GET `/api/history` (auth + filters)
- GET `/api/uploads/<file_id>`
- POST `/api/chat` (optional auth)
- GET `/api/health`

### Model Integration
- Auto-detects Keras `.keras/.h5`, Torch `.pt/.pth`, ONNX `.onnx` under `../AI_Model`
- If only notebook `training2.ipynb` exists, convert to script:
```
jupyter nbconvert --to script AI_Model/training2.ipynb --output AI_Model/model_export.py
```
- Update preprocessing and class names in `app/services/model_service.py` to match training.

### GPU Notes
- For TensorFlow GPU in Docker, base from `nvidia/cuda:12.2.0-cudnn-runtime-ubuntu22.04` and install TF GPU build. Run with `--gpus all`.

### Chatbot Integration
- Default `CHATBOT_MODE=local` loads embeddings and KB from `Chatbot/`
- Set `CHATBOT_MODE=proxy` and `CHATBOT_SERVER_URL` to forward to an external chatbot server.

### Tests
```
pytest -q Backend/tests
```

### Developer Checklist
- Install deps: `pip install -r Backend/requirements.txt`
- Set env: copy `Backend/.env.example` and edit secrets
- Run Mongo (local): `docker compose up mongodb -d` (or Atlas URI)
- Start backend: `python Backend/wsgi.py`
- Register, login, upload, predict via API
- Connect Frontend: set `FRONTEND_ORIGINS` to Vite dev URL
- Docker dev: `docker compose up --build`
