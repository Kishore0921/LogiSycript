from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from datetime import datetime
from enum import Enum


# ─── Enums ─────────────────────────────────────────────────────────────────
class RoleEnum(str, Enum):
    student = "student"
    professional = "professional"


class ResponseTypeEnum(str, Enum):
    codeit = "Code It"
    learn = "Learn"


class DifficultyEnum(str, Enum):
    easy = "Easy"
    medium = "Medium"
    hard = "Hard"


class ChallengeStatusEnum(str, Enum):
    pending = "Pending"
    completed = "Completed"


# ─── Auth Schemas ──────────────────────────────────────────────────────────
class RegisterRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8)
    role: RoleEnum = RoleEnum.student


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class OAuthRequest(BaseModel):
    code: str
    redirect_uri: Optional[str] = None


# ─── User Schemas ──────────────────────────────────────────────────────────
class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: RoleEnum
    streak: int
    avatar_url: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8)


# ─── Question Schemas ──────────────────────────────────────────────────────
class MentorRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=5000)


class QuestionOut(BaseModel):
    id: int
    question: str
    response_type: ResponseTypeEnum
    ai_response: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Bug Vault Schemas ─────────────────────────────────────────────────────
class BugVaultRequest(BaseModel):
    code: str = Field(..., min_length=1)
    language: str = Field(..., min_length=1, max_length=50)
    problem_statement: Optional[str] = Field(None, max_length=2000)


class BugVaultLearnRequest(BaseModel):
    submission_id: int


class MetricScore(BaseModel):
    correctness: float
    readability: float
    maintainability: float
    efficiency: float
    total_score: float


class AnalysisOut(BaseModel):
    id: int
    submission_id: int
    correctness: float
    readability: float
    maintainability: float
    efficiency: float
    total_score: float
    weak_concept: Optional[str]
    error_analysis: Optional[str]
    debugged_code: Optional[str]
    optimization_suggestions: Optional[str]
    time_complexity: Optional[str]
    space_complexity: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ─── Challenge Schemas ─────────────────────────────────────────────────────
class ChallengeOut(BaseModel):
    id: int
    title: str
    description: str
    difficulty: DifficultyEnum
    starter_code: Optional[str]
    learning_objective: Optional[str]
    status: ChallengeStatusEnum
    created_at: datetime

    class Config:
        from_attributes = True


class ChallengeSubmit(BaseModel):
    challenge_id: int
    code: str


# ─── Dashboard Schemas ─────────────────────────────────────────────────────
class StatsOut(BaseModel):
    total_questions: int
    total_analyses: int
    avg_score: float
    challenges_completed: int
    streak: int


class ActivityItem(BaseModel):
    type: str  # "question" | "analysis"
    description: str
    created_at: datetime
    score: Optional[float] = None


class DashboardOut(BaseModel):
    user: UserOut
    stats: StatsOut
    recent_activity: List[ActivityItem]
    weekly_activity: List[dict]
    topic_distribution: List[dict]


# ─── Analytics Schemas ─────────────────────────────────────────────────────
class AnalyticsOut(BaseModel):
    topics_studied: List[dict]
    mistake_categories: List[dict]
    improvement_trend: List[dict]
    weak_concepts: List[str]
    strong_concepts: List[str]
    streak: int
    recommendations: List[str]


# ─── History Schemas ───────────────────────────────────────────────────────
class QuestionHistoryItem(BaseModel):
    id: int
    question: str
    response_type: ResponseTypeEnum
    ai_response: Optional[str]
    created_at: datetime


class AnalysisHistoryItem(BaseModel):
    id: int
    submission_id: int
    language: str
    code_preview: str
    total_score: float
    weak_concept: Optional[str]
    created_at: datetime


class PaginatedQuestions(BaseModel):
    items: List[QuestionHistoryItem]
    total: int
    page: int
    per_page: int


class PaginatedAnalyses(BaseModel):
    items: List[AnalysisHistoryItem]
    total: int
    page: int
    per_page: int


TokenResponse.model_rebuild()
