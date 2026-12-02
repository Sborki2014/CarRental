from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserCreate, UserResponse
from app.auth import get_password_hash, verify_password, create_access_token

router = APIRouter(prefix='/auth', tags=['Authentication'])

@router.post('/register', response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    '''Проверка: не занят ли email'''
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalars().first():
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail = 'Пользователь с таким email уже существует'
        )

    '''Находим роль "client" (по умолчанию все новые юзеры - клиенты)'''
    role_result = await db.execute(select(Role).where(Role.role == 'client'))
    client_role = role_result.scalars().first()

    if not client_role:
        raise HTTPException(
            status_code = status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail = 'Роль "client" не найдена в базе. Рекомендую запустить seed.py'
        )

    '''Хеширование пароля и создание пользователя'''
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email = user_data.email,
        password_hash = hashed_password,
        role_id = client_role.id
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user) # Обновление объекта чтобы получить ID из БД

    return new_user


@router.post('/login')
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    '''Поиск пользователя по email'''
    result = await db.execute(select(User).where(User.email == form_data.username))
    user = result.scalars().first()

    '''Проверка пароля'''
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code = status.HTTP_401_UNAUTHORIZED,
            detail = 'Неверный email или пароль',
            headers = {'WWW-Authenticate': 'Bearer'},
        )

    '''Получаем роль пользователя чтобы зашить ее в токен'''
    role_result = await db.execute(select(Role).where(Role.id == user.role_id))
    role = role_result.scalars().first()

    '''Создание JWT-токена'''
    access_token = create_access_token(
        data = {
            'sub': str(user.id),
            'role': role.role if role else 'client'
        }
    )

    '''Возвращение токена'''
    return {'access_token': access_token, 'token_type': 'bearer'}