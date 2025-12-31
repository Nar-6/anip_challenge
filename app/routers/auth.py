from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.auth import AuthService
from app.utils.auth_utils import get_current_user, get_current_active_user
from app.models.auth import (
    User, UserCreate, UserInDB, Token, LoginRequest,
    PasswordResetRequest, PasswordResetConfirm
)

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.post("/register", response_model=UserInDB, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_data: UserCreate, 
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)
    return auth_service.register_user(user_data)

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)
    login_data = LoginRequest(email=form_data.username, password=form_data.password)
    user = auth_service.authenticate_user(login_data)
    return auth_service.create_user_token(user)

@router.post("/logout")
async def logout(
    token: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)
    auth_service.logout_user(token)
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=UserInDB)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user

@router.post("/password-reset-request")
async def request_password_reset(
    request: PasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)
    user = auth_service.get_user_by_email(request.email)
    
    if user:
        # In a real application, you would send an email here
        reset_token = auth_service.generate_password_reset_token()
        # Store reset_token in database with expiration
        # background_tasks.add_task(send_password_reset_email, user.email, reset_token)
    
    # Always return success to prevent email enumeration
    return {"message": "If the email exists, a password reset link has been sent"}

@router.post("/password-reset-confirm")
async def confirm_password_reset(
    request: PasswordResetConfirm,
    db: Session = Depends(get_db)
):
    auth_service = AuthService(db)
    
    # Verify reset token (implementation depends on how you store it)
    if not auth_service.verify_password_reset_token(request.token):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )
    
    # Get user from token (you need to implement this)
    # user = get_user_from_reset_token(request.token)
    # auth_service.update_user_password(user, request.new_password)
    
    return {"message": "Password has been reset successfully"}