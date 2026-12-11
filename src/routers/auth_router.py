
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from src.db.session import get_db
from src.models.elder import Elder
from src.models.volunteer import Volunteer
from src.models.admin import Admin
from src.utils.pwd import get_password_hash, verify_password

router = APIRouter(prefix="/auth", tags=["认证登录"])

class RegisterElder(BaseModel):
    phone: str
    password: str
    name: str

class LoginForm(BaseModel):
    phone: str
    password: str

# 老人注册
@router.post("/elder/register")
def elder_register(req: RegisterElder, db: Session = Depends(get_db)):
    exists = db.query(Elder).filter(Elder.phone == req.phone).first()
    if exists:
        raise HTTPException(status_code=400, detail="手机号已注册")
    new_elder = Elder(
        phone=req.phone,
        name=req.name,
        hashed_pwd=get_password_hash(req.password)
    )
    db.add(new_elder)
    db.commit()
    return {"msg":"老人注册成功"}

# 老人登录
@router.post("/elder/login")
def elder_login(req: LoginForm, db: Session = Depends(get_db)):
    user = db.query(Elder).filter(Elder.phone == req.phone).first()
    if not user or not verify_password(req.password, user.hashed_pwd):
        raise HTTPException(status_code=401, detail="账号或密码错误")
    return {"msg":"登录成功","role":"elder","id":user.id}

# 志愿者注册
@router.post("/volunteer/register")
def volunteer_register(req: RegisterElder, db: Session = Depends(get_db)):
    exists = db.query(Volunteer).filter(Volunteer.phone == req.phone).first()
    if exists:
        raise HTTPException(status_code=400, detail="手机号已注册")
    new_v = Volunteer(
        phone=req.phone,
        name=req.name,
        hashed_pwd=get_password_hash(req.password)
    )
    db.add(new_v)
    db.commit()
    return {"msg":"志愿者注册成功"}

# 志愿者登录
@router.post("/volunteer/login")
def volunteer_login(req: LoginForm, db: Session = Depends(get_db)):
    user = db.query(Volunteer).filter(Volunteer.phone == req.phone).first()
    if not user or not verify_password(req.password, user.hashed_pwd):
        raise HTTPException(status_code=401, detail="账号或密码错误")
    return {"msg":"登录成功","role":"volunteer","id":user.id}

# 管理员登录（管理员一般后台预先建好，这里只写登录）
@router.post("/admin/login")
def admin_login(req: LoginForm, db: Session = Depends(get_db)):
    user = db.query(Admin).filter(Admin.phone == req.phone).first()
    if not user or not verify_password(req.password, user.hashed_pwd):
        raise HTTPException(status_code=401, detail="账号或密码错误")
    return {"msg":"登录成功","role":"admin","id":user.id}
