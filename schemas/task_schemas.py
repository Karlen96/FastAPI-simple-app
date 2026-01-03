"""
Схемы для задач
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class TaskTranslationRequest(BaseModel):
    """Схема для перевода задачи"""
    language: str = Field(..., description="Язык перевода: hy, ru или en", example="hy")
    question: str = Field(..., description="Текст вопроса на указанном языке", example="Հայերեն հարց")

    class Config:
        json_schema_extra = {
            "example": {
                "language": "hy",
                "question": "Հայերեն հարց"
            }
        }


class CreateTaskRequest(BaseModel):
    """Схема для создания задачи"""
    translations: List[TaskTranslationRequest] = Field(
        ..., 
        description="Список переводов задачи. Минимум один перевод на 'hy' обязателен",
        min_items=1,
        example=[
            {"language": "hy", "question": "Հայերեն հարց"},
            {"language": "ru", "question": "Русский вопрос"},
            {"language": "en", "question": "English question"}
        ]
    )

    class Config:
        json_schema_extra = {
            "example": {
                "translations": [
                    {
                        "language": "hy",
                        "question": "Հայերեն հարց"
                    },
                    {
                        "language": "ru",
                        "question": "Русский вопрос"
                    },
                    {
                        "language": "en",
                        "question": "English question"
                    }
                ]
            }
        }


class UpdateTaskRequest(BaseModel):
    """Схема для обновления задачи"""
    translations: Optional[List[TaskTranslationRequest]] = Field(
        None,
        description="Список переводов задачи (опционально)",
        example=[
            {"language": "hy", "question": "Նոր հայերեն հարց"},
            {"language": "ru", "question": "Новый русский вопрос"}
        ]
    )


class TaskTranslationResponse(BaseModel):
    """Схема ответа с переводом задачи"""
    language: str
    question: str


class TaskResponse(BaseModel):
    """Схема ответа с задачей"""
    id: str
    image_path: Optional[str] = None
    created_at: Optional[str] = None
    translations: List[TaskTranslationResponse]

    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "image_path": "1703123456789.jpg",
                "created_at": "2024-01-15T10:30:00",
                "translations": [
                    {
                        "language": "hy",
                        "question": "Հայերեն հարց"
                    },
                    {
                        "language": "ru",
                        "question": "Русский вопрос"
                    }
                ]
            }
        }


class TaskListResponse(BaseModel):
    """Схема ответа со списком задач"""
    tasks: List[TaskResponse]
    total: int

