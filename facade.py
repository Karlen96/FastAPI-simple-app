from sqlalchemy.orm import Session
from application.register_user.register_user_application_service import execute as execute_user_registration
from schemas.auth_schemas import UserSignUpRequest

def register_user(params: UserSignUpRequest, db: Session):
    return execute_user_registration(params, db)