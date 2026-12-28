import enum
from sqlalchemy import (
    Column, Integer, String, Text, Float, DateTime, ForeignKey,
    Enum, Boolean, Index, JSON
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


# ═══════════════════════════════════════════════════════════════════
# Enums
# ═══════════════════════════════════════════════════════════════════

class RoleEnum(str, enum.Enum):
    student = "student"
    professional = "professional"
    institution_admin = "institution_admin"


class DifficultyEnum(str, enum.Enum):
    easy = "Easy"
    medium = "Medium"
    hard = "Hard"


class ChallengeStatusEnum(str, enum.Enum):
    pending = "Pending"
    completed = "Completed"


class ResponseTypeEnum(str, enum.Enum):
    codeit = "Code It"
    learn = "Learn"


class BugSeverityEnum(str, enum.Enum):
    syntax = "syntax"
    logic = "logic"
    runtime = "runtime"


class NotificationTypeEnum(str, enum.Enum):
    streak_risk = "streak_risk"
    challenge_available = "challenge_available"
    billing = "billing"
    badge_earned = "badge_earned"
    security = "security"
    system = "system"


class SubscriptionTierEnum(str, enum.Enum):
    free = "free"
    pro = "pro"
    institution = "institution"


class SubscriptionStatusEnum(str, enum.Enum):
    active = "active"
    canceled = "canceled"
    past_due = "past_due"
    trialing = "trialing"


# ═══════════════════════════════════════════════════════════════════
# Core Models
# ═══════════════════════════════════════════════════════════════════

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=True)  # nullable for OAuth users
    role = Column(Enum(RoleEnum), default=RoleEnum.student, nullable=False)
    streak = Column(Integer, default=0)
    avatar_url = Column(String(500), nullable=True)
    oauth_provider = Column(String(50), nullable=True)  # 'google' | 'github'
    oauth_id = Column(String(255), nullable=True)
    # ── Gamification fields ──
    total_xp = Column(Integer, default=0)
    level = Column(Integer, default=1)
    # ── Institution fields ──
    institution_id = Column(Integer, ForeignKey("institutions.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    questions = relationship("Question", back_populates="user", cascade="all, delete-orphan")
    submissions = relationship("Submission", back_populates="user", cascade="all, delete-orphan")
    challenges = relationship("Challenge", back_populates="user", cascade="all, delete-orphan")
    badges = relationship("BadgeXPLog", back_populates="user", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")
    subscription = relationship("Subscription", back_populates="user", uselist=False, cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    institution = relationship("Institution", back_populates="members", foreign_keys=[institution_id])


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    token_hash = Column(String(128), unique=True, index=True, nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="refresh_tokens")


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    language = Column(String(50), default="General", nullable=True)
    response_type = Column(Enum(ResponseTypeEnum), nullable=False)
    ai_response = Column(Text, nullable=True)  # JSON stored as text
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="questions")


class Submission(Base):
    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    code = Column(Text, nullable=False)
    language = Column(String(50), nullable=False)
    problem_statement = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="submissions")
    analysis = relationship("Analysis", back_populates="submission", uselist=False, cascade="all, delete-orphan")
    execution_result = relationship("ExecutionResult", back_populates="submission", uselist=False, cascade="all, delete-orphan")
    embedding = relationship("CodeEmbedding", back_populates="submission", uselist=False, cascade="all, delete-orphan")


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, unique=True)
    correctness = Column(Float, default=0)
    readability = Column(Float, default=0)
    maintainability = Column(Float, default=0)
    efficiency = Column(Float, default=0)
    total_score = Column(Float, default=0)
    weak_concept = Column(String(255), nullable=True)
    error_analysis = Column(Text, nullable=True)  # JSON
    debugged_code = Column(Text, nullable=True)
    optimization_suggestions = Column(Text, nullable=True)  # JSON
    time_complexity = Column(String(100), nullable=True)
    space_complexity = Column(String(100), nullable=True)
    learn_response = Column(Text, nullable=True)  # JSON
    ai_provider_used = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    submission = relationship("Submission", back_populates="analysis")
    bugs = relationship("Bug", back_populates="analysis", cascade="all, delete-orphan")
    challenges = relationship("Challenge", back_populates="analysis")


class Challenge(Base):
    __tablename__ = "challenges"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="SET NULL"), nullable=True, index=True)
    language = Column(String(50), default="Python", nullable=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    difficulty = Column(Enum(DifficultyEnum), nullable=False)
    starter_code = Column(Text, nullable=True)
    learning_objective = Column(Text, nullable=True)
    expected_io = Column(Text, nullable=True)
    constraints = Column(Text, nullable=True)
    test_cases = Column(JSON, nullable=True)
    status = Column(Enum(ChallengeStatusEnum), default=ChallengeStatusEnum.pending)
    submission_code = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="challenges")
    analysis = relationship("Analysis", back_populates="challenges")


# ═══════════════════════════════════════════════════════════════════
# Extended & Advanced Models
# ═══════════════════════════════════════════════════════════════════

class Bug(Base):
    __tablename__ = "bugs"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False, index=True)
    severity = Column(Enum(BugSeverityEnum), nullable=False)
    description = Column(Text, nullable=False)
    line_reference = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    analysis = relationship("Analysis", back_populates="bugs")


class ExecutionResult(Base):
    __tablename__ = "execution_results"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False)
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)
    exit_code = Column(Integer, nullable=True)
    runtime_ms = Column(Float, nullable=True)
    memory_kb = Column(Float, nullable=True)
    language = Column(String(50), nullable=True)
    timed_out = Column(Boolean, default=False)
    executor = Column(String(50), nullable=True)  # 'sandbox' | 'judge0'
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    submission = relationship("Submission", back_populates="execution_result")


class BadgeXPLog(Base):
    __tablename__ = "badges_xp_log"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    action = Column(String(100), nullable=False)
    xp_awarded = Column(Integer, default=0)
    badge_name = Column(String(100), nullable=True)
    badge_icon = Column(String(50), nullable=True)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="badges")

    __table_args__ = (
        Index("ix_badges_xp_user_action", "user_id", "action"),
    )


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(Enum(NotificationTypeEnum), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    link = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")

    __table_args__ = (
        Index("ix_notifications_user_read", "user_id", "is_read"),
    )


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True)
    tier = Column(Enum(SubscriptionTierEnum), default=SubscriptionTierEnum.free, nullable=False)
    status = Column(Enum(SubscriptionStatusEnum), default=SubscriptionStatusEnum.active, nullable=False)
    stripe_customer_id = Column(String(255), nullable=True)
    stripe_subscription_id = Column(String(255), nullable=True)
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    ai_calls_today = Column(Integer, default=0)
    ai_calls_reset_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="subscription")


class CodeEmbedding(Base):
    __tablename__ = "code_embeddings"

    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    weak_concept = Column(String(255), nullable=True)
    language = Column(String(50), nullable=True)
    chroma_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    submission = relationship("Submission", back_populates="embedding")

    __table_args__ = (
        Index("ix_embeddings_user_concept", "user_id", "weak_concept"),
    )


class CollabSession(Base):
    __tablename__ = "collab_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_code = Column(String(20), unique=True, index=True, nullable=False)
    title = Column(String(255), nullable=False)
    language = Column(String(50), default="python")
    code_content = Column(Text, default="")
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    is_active = Column(Boolean, default=True)
    participant_ids = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", foreign_keys=[owner_id])


class Institution(Base):
    __tablename__ = "institutions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(100), unique=True, index=True, nullable=False)
    admin_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    plagiarism_threshold = Column(Float, default=0.85)
    ai_detection_threshold = Column(Float, default=0.70)
    max_members = Column(Integer, default=100)
    settings = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    admin = relationship("User", foreign_keys=[admin_id])
    members = relationship("User", back_populates="institution", foreign_keys=[User.institution_id])


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50), nullable=True)
    resource_id = Column(Integer, nullable=True)
    details = Column(JSON, nullable=True)
    result = Column(String(50), nullable=True)
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        Index("ix_audit_user_action", "user_id", "action"),
        Index("ix_audit_timestamp", "timestamp"),
    )
