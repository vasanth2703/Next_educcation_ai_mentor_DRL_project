# Next-Gen Education AI Mentor

## Project Description
This project aims to create an intelligent education mentor powered by AI, specifically designed to generate questions and adapt to a student's learning curve using reinforcement learning (DRL) principles. The system provides a dynamic learning experience by offering personalized questions based on topic and difficulty, and tracks student progress to optimize future question generation.

## Features
- **AI-Powered Question Generation**: Utilizes Large Language Models (LLMs) to generate diverse and relevant questions based on specified topics and difficulty levels.
- **Adaptive Learning**: Incorporates a simplified reinforcement learning (RL) model to adjust question difficulty based on student performance, optimizing the learning path.
- **Interactive Interface**: A user-friendly frontend allows students to generate questions, submit answers, and view their learning progress.
- **Modular Backend**: A FastAPI backend handles question generation, answer submission, and learning curve tracking, interacting with an LLM service.
- **Local LLM Integration**: Supports integration with local LLMs (e.g., via Ollama) for question generation, providing flexibility and privacy.

## Technologies Used
**Backend**:
- Python 3.9+
- FastAPI
- Uvicorn
- httpx
- orjson
- numpy
- python-dotenv

**Frontend**:
- React
- TypeScript
- Vite
- npm

**Database (Optional/Future)**:
- Supabase (for potential user management, learning curve persistence, etc.)

**LLM Integration**:
- Ollama (for local LLM hosting)

## Setup

### Prerequisites
- Node.js (LTS version) and npm
- Python 3.9+
- Git
- Ollama (if using a local LLM)

### 1. Clone the repository
```bash
git clone https://github.com/vasanth2703/Next_educcation_ai_mentor_DRL_project.git
cd Next_educcation_ai_mentor_DRL_project
```

### 2. Backend Setup
Navigate to the `backend` directory, create a virtual environment, install dependencies, and configure environment variables.

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # On Windows
# source .venv/bin/activate # On macOS/Linux
pip install -r requirements.txt
```

Create a `.env` file in the `backend` directory based on `.env.example`. At a minimum, you might want to configure `OLLAMA_BASE_URL` and `OLLAMA_MODEL` if you are using a local Ollama instance.

### 3. Frontend Setup
Navigate to the `frontend` directory and install dependencies.

```bash
cd ../frontend
npm install
```

### 4. Ollama Setup (Optional, for local LLM)
If you plan to use a local LLM, ensure Ollama is installed and running. You can download Ollama from [ollama.ai](https://ollama.ai/). After installation, pull the desired model (e.g., `deepseek-r1:1.5b`):

```bash
ollama pull deepseek-r1:1.5b
```

## Usage

### 1. Start the Backend Server
From the `backend` directory:
```bash
.venv\Scripts\activate   # On Windows
# source .venv/bin/activate # On macOS/Linux
uvicorn app:app --reload --log-level debug
```
The backend server will run on `http://127.0.0.1:8000`.

### 2. Start the Frontend Development Server
From the `frontend` directory:
```bash
npm run dev
```
The frontend application will be accessible at `http://localhost:5173/`.

### 3. Interact with the Application
Open your browser to `http://localhost:5173/`. You can:
- Enter a topic and difficulty to generate questions.
- Submit answers to see if they are correct and observe the adaptive learning in action.

## Contributing
Contributions are welcome! Please feel free to fork the repository, create a new branch, and submit a pull request. For major changes, please open an issue first to discuss what you would like to change.

## License
This project is licensed under the MIT License - see the LICENSE file for details (if applicable).
