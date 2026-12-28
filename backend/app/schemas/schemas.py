from datetime import datetime
from enum import Enum
from typing import Any, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ─── Enums ─────────────────────────────────────────────────────────────────
class RoleEnum(str, Enum):
    student = "student"
    professional = "professional"
    institution_admin = "institution_admin"


class PublicRoleEnum(str, Enum):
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
    password: str = Field(..., min_length=8, max_length=128)
    role: PublicRoleEnum = PublicRoleEnum.student


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    user: "UserOut"


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: Optional[str] = None


class OAuthRequest(BaseModel):
    code: str
    redirect_uri: Optional[str] = None
    state: Optional[str] = None


# ─── User Schemas ──────────────────────────────────────────────────────────
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: RoleEnum
    streak: int
    total_xp: int = 0
    level: int = 1
    avatar_url: Optional[str] = None
    oauth_provider: Optional[str] = None
    created_at: datetime


class ProfileUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    role: Optional[PublicRoleEnum] = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


# ─── Question Schemas ──────────────────────────────────────────────────────
class MentorRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=5000)
    language: Optional[str] = Field("General", max_length=50)
    context: Optional[str] = Field(None, max_length=4000)


class QuestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    question: str
    language: Optional[str] = "General"
    response_type: ResponseTypeEnum
    ai_response: Optional[str] = None
    created_at: datetime


# ─── Bug Vault Schemas ─────────────────────────────────────────────────────
class BugVaultRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)
    language: str = Field(..., min_length=1, max_length=50)
    problem_statement: Optional[str] = Field(None, max_length=2000)
    run_execution: bool = False


class BugVaultLearnRequest(BaseModel):
    submission_id: int


class MetricScore(BaseModel):
    correctness: float
    readability: float
    maintainability: float
    efficiency: float
    total_score: float


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    submission_id: int
    correctness: float
    readability: float
    maintainability: float
    efficiency: float
    total_score: float
    weak_concept: Optional[str] = None
    error_analysis: Optional[str] = None
    debugged_code: Optional[str] = None
    optimization_suggestions: Optional[str] = None
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None
    created_at: datetime


# ─── Challenge Schemas ─────────────────────────────────────────────────────
class ChallengeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    analysis_id: Optional[int] = None
    language: Optional[str] = "Python"
    title: str
    description: str
    difficulty: DifficultyEnum
    starter_code: Optional[str] = None
    learning_objective: Optional[str] = None
    expected_io: Optional[str] = None
    constraints: Optional[str] = None
    test_cases: Optional[Any] = None
    status: ChallengeStatusEnum
    submission_code: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class ChallengeSubmit(BaseModel):
    challenge_id: int
    code: str = Field(..., min_length=1, max_length=50000)


class ChallengeCompleteRequest(BaseModel):
    challenge_id: Optional[int] = None
    code: Optional[str] = None


# ─── Dashboard Schemas ─────────────────────────────────────────────────────
class StatsOut(BaseModel):
    total_questions: int
    total_analyses: int
    avg_score: float
    total_challenges: int = 0
    challenges_completed: int
    pending_challenges: int = 0
    streak: int


class ActivityItem(BaseModel):
    type: str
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
    language: Optional[str] = "General"
    response_type: ResponseTypeEnum
    ai_response: Optional[str] = None
    created_at: datetime


class AnalysisHistoryItem(BaseModel):
    id: int
    submission_id: int
    language: str
    code_preview: str
    total_score: float
    weak_concept: Optional[str] = None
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
