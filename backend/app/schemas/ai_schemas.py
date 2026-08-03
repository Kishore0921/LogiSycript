from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ComplexityInfo(BaseModel):
    time: str = Field(default="O(N)")
    space: str = Field(default="O(1)")
    explanation: Optional[str] = None


class MetricScoreDetails(BaseModel):
    correctness: float = Field(ge=0, le=25)
    readability: float = Field(ge=0, le=25)
    maintainability: float = Field(ge=0, le=25)
    efficiency: float = Field(ge=0, le=25)
    total_score: float = Field(ge=0, le=100)
    justification: Optional[str] = ""


class ErrorAnalysisDetails(BaseModel):
    syntax_errors: List[str] = Field(default_factory=list)
    logic_errors: List[str] = Field(default_factory=list)
    runtime_risks: List[str] = Field(default_factory=list)


class OptimizationSuggestion(BaseModel):
    title: str
    description: str
    impact: str = "Medium"  # High, Medium, Low


class CodeItResponseSchema(BaseModel):
    explanation: str
    example_code: str
    language: str = "General"
    best_practice_solution: Optional[str] = None
    complexity: Optional[ComplexityInfo] = None
    key_concepts: List[str] = Field(default_factory=list)
    common_pitfalls: List[str] = Field(default_factory=list)


class ConceptDetail(BaseModel):
    name: str
    description: str


class LearnResponseSchema(BaseModel):
    beginner_explanation: str
    real_world_example: str
    key_concepts: List[ConceptDetail] = Field(default_factory=list)
    related_topics: List[str] = Field(default_factory=list)
    learning_tips: List[str] = Field(default_factory=list)
    practice_exercise: str


class CodeAnalysisResponseSchema(BaseModel):
    metrics: MetricScoreDetails
    error_analysis: ErrorAnalysisDetails
    debugged_code: str
    optimization_suggestions: List[OptimizationSuggestion] = Field(default_factory=list)
    complexity: ComplexityInfo
    weak_concept: str
    overall_feedback: str


class LearnFromErrorsResponseSchema(BaseModel):
    why_errors_occurred: str
    step_by_step_fix: List[str] = Field(default_factory=list)
    concept_explanation: str
    best_practices: List[str] = Field(default_factory=list)
    analogies: str
    further_resources: List[str] = Field(default_factory=list)


class ChallengeResponseSchema(BaseModel):
    title: str
    description: str
    difficulty: str  # Easy, Medium, Hard
    starter_code: str
    learning_objective: str


class RecommendationsResponseSchema(BaseModel):
    recommendations: List[str] = Field(default_factory=list)
