from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from models.user.user import User
from schemas.auth_schemas import UserSignUpRequest
from shared.transaction_manager import TransactionManager


def execute(params: UserSignUpRequest, db: Session):
    """
    Creates a new user in the database with a transaction.
    """
    transaction_manager = TransactionManager(db)

    try:
        with transaction_manager.transaction() as session:
            # Create a new user object and add it to the session
            new_user = User(email=params.email, password=params.password)
            session.add(new_user)

    except IntegrityError as e:
        raise ValueError('User already registered') from e

    return new_user
