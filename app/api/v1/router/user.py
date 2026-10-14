from fastapi import APIRouter, status
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/user",tags=["user"])

# @router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
# async def create_user(data: UserCreate, service: UserServiceDep):
#     return await service.create(data)