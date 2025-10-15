from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any

class QuestionGenRequest(BaseModel):
    topic: str
    difficulty: int = Field(ge=1, le=5)
    num_options: int = 4
    level: Optional[Literal["remember","understand","apply","analyze","evaluate","create"]] = None
    style: Optional[str] = None  # mcq, short, numeric, coding

class Question(BaseModel):
    id: str
    topic: str
    difficulty: int
    text: str
    options: List[str] = []
    correct_index: Optional[int] = None
    answer: Optional[str] = None
    explanation: Optional[str] = None
    meta: Dict[str, Any] = {}

class SubmitAnswerRequest(BaseModel):
    student_id: str
    question_id: str
    selected_index: Optional[int] = None
    free_text: Optional[str] = None

class SubmitAnswerResponse(BaseModel):
    correct: bool
    reward: float
    next_difficulty: int
    updated_theta: float
    tracker: Dict[str, Any]

class RLActionRequest(BaseModel):
    student_id: str
    topic: str
    context: Dict[str, Any]

class RLActionResponse(BaseModel):
    difficulty: int
    source: Literal["bandit","a3c"]

class LearningCurvePoint(BaseModel):
    step: int
    accuracy_ma: float
    topic: str

class LearningCurveResponse(BaseModel):
    points: List[LearningCurvePoint]
