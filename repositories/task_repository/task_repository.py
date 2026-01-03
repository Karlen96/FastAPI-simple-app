"""
Репозиторий для работы с задачами (Task)

Содержит методы для CRUD операций с задачами и их переводами
"""
from sqlalchemy.orm import Session
from models.task.task import Task, TaskTranslation


class TaskRepository:
    """Репозиторий для работы с задачами"""

    @staticmethod
    def create(session: Session, image_path: str = None) -> Task:
        """Создает новую задачу"""
        task = Task(image_path=image_path)
        session.add(task)
        session.flush()  # Получаем ID задачи
        return task

    @staticmethod
    def get_by_id(session: Session, task_id: str) -> Task | None:
        """Получает задачу по ID со всеми переводами"""
        return session.query(Task).filter(Task.id == task_id).first()

    @staticmethod
    def get_all(session: Session) -> list[type[Task]]:
        """Получает все задачи со всеми переводами"""
        return session.query(Task).all()

    @staticmethod
    def update(session: Session, task_id: str, image_path: str = None) -> Task | None:
        """Обновляет задачу"""
        task = TaskRepository.get_by_id(session, task_id)
        if task:
            if image_path is not None:
                task.image_path = image_path
        return task

    @staticmethod
    def delete(session: Session, task_id: str) -> bool:
        """Удаляет задачу (и все её переводы)"""
        task = TaskRepository.get_by_id(session, task_id)
        if task:
            session.delete(task)
            return True
        return False

    @staticmethod
    def add_translation(session: Session, task_id: str, language: str, question: str) -> TaskTranslation:
        """Добавляет перевод к задаче"""
        translation = TaskTranslation(task_id=task_id, language=language, question=question)
        session.add(translation)
        return translation

    @staticmethod
    def get_translation(session: Session, task_id: str, language: str) -> TaskTranslation | None:
        """Получает перевод задачи на определенный язык"""
        return session.query(TaskTranslation).filter(
            TaskTranslation.task_id == task_id,
            TaskTranslation.language == language
        ).first()

    @staticmethod
    def update_translation(session: Session, task_id: str, language: str, question: str) -> TaskTranslation | None:
        """Обновляет перевод задачи"""
        translation = TaskRepository.get_translation(session, task_id, language)
        if translation:
            translation.question = question
        return translation

    @staticmethod
    def delete_translation(session: Session, task_id: str, language: str) -> bool:
        """Удаляет перевод задачи"""
        translation = TaskRepository.get_translation(session, task_id, language)
        if translation:
            session.delete(translation)
            return True
        return False

