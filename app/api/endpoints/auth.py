from pyiceberg.catalog.rest import HttpMethod
from fastapi import APIRouter, HTTPException, status, Depends, Response, Cookie
from app.db.db import get_supabase
from app.schemas.auth import EmailAuthRequest, VerifyOTPRequest, RefreshRequest, TokenResponse
from app.api import deps
from app.core.config import settings

router = APIRouter()

@router.post('/send-otp', status_code=200)
async def send_otp(request: EmailAuthRequest):
    supabase = get_supabase()

    try:
        supabase.auth.sign_in_with_otp({
            'email': request.email,
        })
        return {
            'message': 'OTP sent to email',
            'email': request.email
        }
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post('/verify-otp', response_model=TokenResponse)
async def verify_otp(request: VerifyOTPRequest, response: Response):
    supabase = get_supabase()

    try:
        auth_response = supabase.auth.verify_otp({
            'email': request.email,
            'token': request.otp,
            'type': 'email'
        })

        if not auth_response.session:
            raise HTTPException(status_code=401, detail='Invalid or expired OTP')
        
        profile_request = supabase.table('profiles') \
            .select('username') \
            .eq('id', auth_response.user.id) \
            .single() \
            .execute()
        
        is_prod = settings.ENV == 'production'
        
        response.set_cookie(
            key='refresh_token',
            value=auth_response.session.refresh_token,
            httponly=True,
            secure=True if is_prod else False,
            samesite='none' if is_prod else 'lax',
            max_age=30*24*60*60,
            path='/api/auth'
        )

        return TokenResponse(
            access_token=auth_response.session.access_token,
            user_id=auth_response.user.id,
            username=profile_request.data['username']
        )
    
    except Exception as e:
        import traceback
        print("\n--- ERROR IN VERIFY-OTP ---")
        traceback.print_exc()
        print("---------------------------\n")
        raise HTTPException(status_code=401, detail=f'Authentication failed: {str(e)}')
    
@router.post('/refresh', response_model=TokenResponse)
async def refresh_token(response: Response, refresh_token: str = Cookie(None)):
    if not refresh_token:
        raise HTTPException(status_code=401, detail='Session expired. Please log in again')
    
    supabase = get_supabase()
    try:
        auth_response = supabase.auth.refresh_session(refresh_token)

        if not auth_response.session:
            raise HTTPException(status_code=401, detail='Invalid refresh token')
        
        is_prod = settings.ENV == 'production'
        
        response.set_cookie(
            key='refresh_token',
            value=auth_response.session.refresh_token,
            httponly=True,
            secure=True if is_prod else False,
            samesite='none' if is_prod else 'lax',
            max_age=30*24*60*60,
            path='/api/auth'
        )

        profile_result = supabase.table('profiles') \
            .select('username') \
            .eq('id', auth_response.user.id) \
            .single() \
            .execute()
        
        return TokenResponse(
            access_token=auth_response.session.access_token,
            user_id=auth_response.user.id,
            username=profile_result.data['username']
        )
    
    except Exception as e:
        import traceback
        print("\n--- ERROR IN REFRESH SESS ---")
        traceback.print_exc()
        print("-----------------------------\n")
        raise HTTPException(status_code=401, detail=f'Could not refresh session: {str(e)}')

@router.post('/logout')
async def logout(response: Response, user=Depends(deps.get_current_user)):
    supabase = get_supabase()

    try:
        supabase.auth.sign_out()
    
    except Exception:
        pass

    finally:
        is_prod = settings.ENV == 'production'
        response.delete_cookie(
            key='refresh_token', 
            path='/api/auth',
            secure=True if is_prod else False,
            samesite='none' if is_prod else 'lax'
        )
        
    return {'message': 'Logged out successfully'}