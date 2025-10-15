import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models.schemas import (QuestionGenRequest, Question, SubmitAnswerRequest, SubmitAnswerResponse,
                            RLActionRequest, RLActionResponse, LearningCurveResponse, LearningCurvePoint)
import numpy as np
import uuid, time, os, json
from dotenv import load_dotenv
from services.llm import LLMService

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(title="Next-Gen Education AI Mentor")

llm_service = LLMService()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)

# Simplified environment for student simulation
class SimpleStudentEnv:
    def __init__(self, topic):
        self.topic = topic
        self.theta = 0.5  # student knowledge level
        
    def step(self, difficulty):
        # Simple probability model: p_correct decreases as difficulty increases relative to knowledge
        p_correct = max(0.1, min(0.9, 1.0 - 0.15 * (difficulty - self.theta * 5)))
        correct = np.random.random() < p_correct
        
        # Update knowledge based on result
        if correct:
            self.theta = min(1.0, self.theta + 0.05)
            reward = 1.0
        else:
            self.theta = max(0.1, self.theta - 0.02)
            reward = 0.0
            
        return correct, reward, {"theta": self.theta, "p_correct": p_correct}

# Simple bandit algorithm
class SimpleBandit:
    def __init__(self):
        self.counts = [1] * 5  # arms 1-5 (difficulties)
        self.values = [0.5] * 5
        
    def select(self, context=None):
        # Epsilon-greedy strategy
        if np.random.random() < 0.2:  # exploration
            return np.random.randint(0, 5)
        else:  # exploitation
            return np.argmax(self.values)
    
    def update(self, arm, context, reward):
        self.counts[arm] += 1
        self.values[arm] = self.values[arm] + (reward - self.values[arm]) / self.counts[arm]

_bandit = SimpleBandit()
_envs = {}  # key: (student_id, topic) -> StudentEnv

def get_env(student_id: str, topic: str) -> SimpleStudentEnv:
    key = (student_id, topic)
    if key not in _envs:
        _envs[key] = SimpleStudentEnv(topic)
    return _envs[key]

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/api/generate_question", response_model=Question)
async def generate_question(req: QuestionGenRequest):
    logger.info(f"Received request to generate question for topic: {req.topic}, difficulty: {req.difficulty}")
    try:
        # Get question data directly from LLM service
        llm_question_data = await llm_service.generate_question(
            topic=req.topic,
            difficulty=req.difficulty,
            num_options=req.num_options,
            level=req.level,
            style=req.style
        )
        
        logger.info(f"LLM response: {llm_question_data}")
        
        # Ensure the 'options' field is a list of strings
        if not isinstance(llm_question_data.get("options"), list):
            llm_question_data["options"] = ["Option A", "Option B", "Option C", "Option D"]
            logger.warning("LLM response missing options, using defaults")
        
        # Ensure question text exists
        question_text = llm_question_data.get("question", "")
        if not question_text:
            question_text = "Generated question text missing"
            logger.warning("LLM response missing question text, using default")

        # Ensure correct_index is within bounds
        correct_index = llm_question_data.get("correct_index", 0)
        if not (0 <= correct_index < len(llm_question_data["options"])):
            correct_index = 0 # Default to 0 if out of bounds
            logger.warning(f"Correct index {correct_index} out of bounds, defaulting to 0")

        q = Question(
            id=str(uuid.uuid4()),
            topic=req.topic,
            difficulty=req.difficulty,
            text=question_text,
            options=llm_question_data.get("options", []),
            correct_index=correct_index,
            answer=llm_question_data.get("answer", ""),
            explanation=llm_question_data.get("explanation", "No explanation provided."),
            meta={"level": req.level, "style": req.style}
        )
        logger.info(f"Returning question: {q}")
        return q
    except Exception as e:
        logger.error(f"Error generating question: {str(e)}", exc_info=True)
        # Return a fallback question instead of raising an exception
        return Question(
            id=str(uuid.uuid4()),
            topic=req.topic,
            difficulty=req.difficulty,
            text=f"Error generating question for {req.topic}: {str(e)}",
            options=["Option A", "Option B", "Option C", "Option D"],
            correct_index=0,
            answer="Option A",
            explanation="This is a fallback question due to an error in generation.",
            meta={"level": req.level, "style": req.style, "error": True}
        )

@app.post("/api/submit_answer", response_model=SubmitAnswerResponse)
def submit_answer(req: SubmitAnswerRequest):
    # Simplified answer submission
    logger.info(f"Received answer submission for student {req.student_id}, question {req.question_id}, selected_index {req.selected_index}")
    env = get_env(req.student_id, "calculus")  # Default to calculus if not specified
    difficulty = 3  # Default difficulty
    
    correct = req.selected_index == 0  # First option is always correct in simplified version
    correct, reward, info = env.step(difficulty)
    logger.info(f"After env.step: correct={correct}, reward={reward}, info={info}")
    
    if req.selected_index is not None:
        correct = (req.selected_index == 0)  # First option is always correct
        reward = 1.0 if correct else 0.0
    
    arm = _bandit.select()
    _bandit.update(arm, None, reward)
    next_diff = arm + 1
    
    tracker = {"theta": info["theta"], "p_correct": info["p_correct"]}
    
    response = SubmitAnswerResponse(
        correct=correct, 
        reward=reward, 
        next_difficulty=next_diff,
        updated_theta=info["theta"], 
        tracker=tracker
    )
    logger.info(f"Returning response: {response.model_dump_json()}")
    return response

@app.post("/api/rl_action", response_model=RLActionResponse)
def rl_action(req: RLActionRequest):
    arm = _bandit.select()
    difficulty = arm + 1
    return RLActionResponse(difficulty=difficulty, source="bandit")

@app.get("/api/learning_curve", response_model=LearningCurveResponse)
def learning_curve(student_id: str, topic: str):
    # Generate synthetic learning curve data
    pts = []
    acc = 0.5  # Starting accuracy
    
    for i in range(1, 21):  # Generate 20 points
        # Gradually improve accuracy with some noise
        acc = min(0.95, acc + 0.02 + 0.01 * np.random.randn())
        pts.append(LearningCurvePoint(step=i, accuracy_ma=acc, topic=topic))
    
    return LearningCurveResponse(points=pts)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
