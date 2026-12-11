from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from datetime import datetime
from passlib.context import CryptContext
from contextlib import asynccontextmanager
import traceback

# ---------------------- 密码加密配置 ----------------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# ---------------------- 数据库初始化 SQLite ----------------------
SQLALCHEMY_DATABASE_URL = "sqlite:///./elder_care.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# lifespan 启动事件：服务启动时自动建表
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动：创建所有表
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭服务逻辑（这里不需要）

app = FastAPI(title="社区智慧养老服务平台API", lifespan=lifespan)

# 全局异常捕获，方便调试
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": str(exc),
            "trace": traceback.format_exc()
        }
    )

# ---------------------- 数据库表模型 ----------------------
# 老人表
class DbElder(Base):
    __tablename__ = "elder"
    id = Column(Integer, primary_key=True, index=True)
    elder_name = Column(String(50))
    phone = Column(String(20), unique=True)
    password_hash = Column(String(200))  # 存储加密后的密码
    chronic_disease = Column(Text, nullable=True)        # 慢病
    health_note = Column(Text, nullable=True)            # 健康档案备注
    emergency_contact_name = Column(String(50), nullable=True)   # 紧急联系人姓名
    emergency_contact_phone = Column(String(20), nullable=True)   # 紧急联系人电话
    create_time = Column(DateTime, default=datetime.now)

# 志愿者表
class DbVolunteer(Base):
    __tablename__ = "volunteer"
    id = Column(Integer, primary_key=True, index=True)
    vol_name = Column(String(50))
    phone = Column(String(20), unique=True)
    password_hash = Column(String(200))

# 管理员表
class DbAdmin(Base):
    __tablename__ = "admin"
    id = Column(Integer, primary_key=True, index=True)
    admin_name = Column(String(50))
    password_hash = Column(String(200))

# 服务工单表
class DbServiceOrder(Base):
    __tablename__ = "service_order"
    id = Column(Integer, primary_key=True, index=True)
    elder_id = Column(Integer)
    service_type = Column(String(50))   # 助洁 / 助餐 / 助医 /陪护
    service_time = Column(DateTime)
    # 工单状态：pending_review待审核 / pending待派单 / assigned已派单 / finished已完成 / cancel驳回取消
    order_status = Column(String(30), default="pending_review")
    volunteer_id = Column(Integer, nullable=True)
    service_finish_note = Column(Text, nullable=True)  # 服务完成情况/志愿者反馈
    create_time = Column(DateTime, default=datetime.now)

# 紧急求助告警表
class DbEmergencyAlarm(Base):
    __tablename__ = "emergency_alarm"
    id = Column(Integer, primary_key=True, index=True)
    elder_id = Column(Integer)
    alarm_desc = Column(Text, nullable=True)
    handle_status = Column(String(30), default="unhandled") # unhandled未处理 / handled已处理
    create_time = Column(DateTime, default=datetime.now)

# 获取数据库会话依赖
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------------- Pydantic 请求体模型 ----------------------
class ElderRegisterReq(BaseModel):
    phone: str
    password: str
    elder_name: str

class ElderLoginReq(BaseModel):
    phone: str
    password: str

# ========== 新增志愿者注册、登录Schema ==========
class VolunteerRegisterReq(BaseModel):
    phone: str
    password: str
    vol_name: str

class VolunteerLoginReq(BaseModel):
    phone: str
    password: str

class HealthArchiveReq(BaseModel):
    elder_id: int
    chronic_disease: str | None = None
    health_note: str | None = None
    emergency_contact_name: str | None = None
    emergency_contact_phone: str | None = None

class CreateOrderReq(BaseModel):
    elder_id: int
    service_type: str
    service_time: datetime

class AuditOrderReq(BaseModel):
    order_id: int
    audit_result: str   # pass 通过 / reject 驳回
    reject_reason: str | None = None

class AssignVolunteerReq(BaseModel):
    order_id: int
    volunteer_id: int

class UpdateOrderStatusReq(BaseModel):
    order_id: int
    new_status: str
    service_finish_note: str | None = None

class EmergencyAlarmReq(BaseModel):
    elder_id: int
    alarm_desc: str | None = None

# ====================== API接口 ======================
@app.post("/api/elder/register", summary="老人注册【老师可以自己注册账号】")
def elder_register(req: ElderRegisterReq, db: Session = Depends(get_db)):
    # 判断手机号是否已经注册
    exist = db.query(DbElder).filter(DbElder.phone == req.phone).first()
    if exist:
        raise HTTPException(status_code=400, detail="该手机号已经注册")
    new_elder = DbElder(
        elder_name=req.elder_name,
        phone=req.phone,
        password_hash=get_password_hash(req.password)
    )
    db.add(new_elder)
    db.commit()
    db.refresh(new_elder)
    return {"code":200, "msg":"注册成功", "elder_id": new_elder.id}

@app.post("/api/elder/login", summary="老人登录")
def elder_login(req: ElderLoginReq, db: Session = Depends(get_db)):
    elder = db.query(DbElder).filter(DbElder.phone == req.phone).first()
    if not elder or not verify_password(req.password, elder.password_hash):
        raise HTTPException(status_code=401, detail="手机号或者密码错误")
    return {"code": 200, "msg":"登录成功", "data":{"elder_id":elder.id, "name":elder.elder_name}}

# ========== 新增：志愿者注册接口 ==========
@app.post("/api/volunteer/register", summary="志愿者注册")
def volunteer_register(req: VolunteerRegisterReq, db: Session = Depends(get_db)):
    exist = db.query(DbVolunteer).filter(DbVolunteer.phone == req.phone).first()
    if exist:
        raise HTTPException(status_code=400, detail="该手机号已经注册志愿者")
    new_vol = DbVolunteer(
        vol_name=req.vol_name,
        phone=req.phone,
        password_hash=get_password_hash(req.password)
    )
    db.add(new_vol)
    db.commit()
    db.refresh(new_vol)
    return {"code":200, "msg":"志愿者注册成功", "volunteer_id": new_vol.id}

# ========== 新增：志愿者登录接口（可选，配套加上） ==========
@app.post("/api/volunteer/login", summary="志愿者登录")
def volunteer_login(req: VolunteerLoginReq, db: Session = Depends(get_db)):
    vol = db.query(DbVolunteer).filter(DbVolunteer.phone == req.phone).first()
    if not vol or not verify_password(req.password, vol.password_hash):
        raise HTTPException(status_code=401, detail="手机号或者密码错误")
    return {"code":200, "msg":"志愿者登录成功", "data":{"volunteer_id":vol.id, "name":vol.vol_name}}

@app.post("/api/elder/save_health", summary="老人填写/更新健康档案（含紧急联系人）")
def save_health_archive(req: HealthArchiveReq, db: Session = Depends(get_db)):
    elder = db.query(DbElder).filter(DbElder.id == req.elder_id).first()
    if not elder:
        raise HTTPException(status_code=404, detail="老人用户不存在")
    elder.chronic_disease = req.chronic_disease
    elder.health_note = req.health_note
    elder.emergency_contact_name = req.emergency_contact_name
    elder.emergency_contact_phone = req.emergency_contact_phone
    db.commit()
    return {"code":200, "msg":"健康档案保存成功"}

@app.get("/api/elder/get_health/{elder_id}", summary="老人查看健康档案（含紧急联系人）")
def get_health_archive(elder_id:int, db: Session = Depends(get_db)):
    elder = db.query(DbElder).filter(DbElder.id == elder_id).first()
    if not elder:
        raise HTTPException(status_code=404, detail="老人用户不存在")
    return {
        "code":200,
        "data":{
            "elder_id":elder.id,
            "name":elder.elder_name,
            "chronic_disease": elder.chronic_disease,
            "health_note": elder.health_note,
            "emergency_contact_name": elder.emergency_contact_name,
            "emergency_contact_phone": elder.emergency_contact_phone
        }
    }

@app.post("/api/order/create", summary="老人提交养老服务预约工单，默认【待审核pending_review】")
def create_service_order(req: CreateOrderReq, db: Session = Depends(get_db)):
    new_order = DbServiceOrder(
        elder_id=req.elder_id,
        service_type=req.service_type,
        service_time=req.service_time,
        order_status="pending_review"
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return {"code":200, "msg":"工单提交成功，等待管理员审核", "order_id": new_order.id}

@app.post("/api/admin/audit_order", summary="社区管理员：审核工单（通过 / 驳回）")
def admin_audit_order(req: AuditOrderReq, db: Session = Depends(get_db)):
    order = db.query(DbServiceOrder).filter(DbServiceOrder.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if order.order_status != "pending_review":
        raise HTTPException(status_code=400, detail="只有待审核状态的工单才可以审核")

    if req.audit_result == "pass":
        order.order_status = "pending"
    elif req.audit_result == "reject":
        order.order_status = "cancel"
    else:
        raise HTTPException(status_code=400, detail="audit_result只能是 pass 或者 reject")
    db.commit()
    return {"code":200, "msg":f"工单审核完成，当前状态：{order.order_status}"}

@app.post("/api/admin/assign_volunteer", summary="社区管理员：审核通过后，分配志愿者（仅pending待派单状态可派单）")
def admin_assign_volunteer(req: AssignVolunteerReq, db: Session = Depends(get_db)):
    order = db.query(DbServiceOrder).filter(DbServiceOrder.id == req.order_id).first()
    volunteer = db.query(DbVolunteer).filter(DbVolunteer.id == req.volunteer_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if not volunteer:
        raise HTTPException(status_code=404, detail="志愿者不存在")
    if order.order_status != "pending":
        raise HTTPException(status_code=400, detail="只有【待派单pending】的工单才可以分配志愿者，请先完成审核")
    order.volunteer_id = req.volunteer_id
    order.order_status = "assigned"
    db.commit()
    return {"code":200, "msg":"志愿者分配完成，状态变更为已派单assigned"}

@app.post("/api/volunteer/update_order_status", summary="志愿者接收工单，修改状态+填写服务完成情况反馈")
def volunteer_update_order(req: UpdateOrderStatusReq, db: Session = Depends(get_db)):
    order = db.query(DbServiceOrder).filter(DbServiceOrder.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if order.order_status != "assigned":
        raise HTTPException(status_code=400, detail="工单未派单，志愿者不能修改状态")
    order.order_status = req.new_status
    if req.service_finish_note is not None:
        order.service_finish_note = req.service_finish_note
    db.commit()
    return {"code":200, "msg":"工单状态更新，服务完成情况已保存"}

@app.post("/api/alarm/create", summary="一键紧急求助，生成告警记录")
def create_emergency_alarm(req: EmergencyAlarmReq, db: Session = Depends(get_db)):
    alarm = DbEmergencyAlarm(
        elder_id=req.elder_id,
        alarm_desc=req.alarm_desc,
        handle_status="unhandled"
    )
    db.add(alarm)
    db.commit()
    db.refresh(alarm)
    return {"code":200, "msg":"紧急求助告警已生成", "alarm_id":alarm.id}

@app.get("/api/admin/all_order", summary="管理员查询全部工单列表（查看全部状态工单）")
def get_all_order(db: Session = Depends(get_db)):
    orders = db.query(DbServiceOrder).all()
    res = []
    for o in orders:
        res.append({
            "order_id":o.id,
            "elder_id":o.elder_id,
            "service_type":o.service_type,
            "status":o.order_status,
            "volunteer_id":o.volunteer_id,
            "service_finish_note": o.service_finish_note
        })
    return {"code":200, "data":res}

# ==========初始化测试志愿者账号【需要时再打开】========
# def init_test_data(db: Session):
#     if not db.query(DbVolunteer).filter(DbVolunteer.phone=="13900139001").first():
#         vol1=DbVolunteer(
#             vol_name="李志愿者",
#             phone="13900139001",
#             password_hash=get_password_hash("123456")
#         )
#         db.add(vol1)
#     db.commit()
#
# @app.on_event("startup")
# def init_data():
#     db = next(get_db())
#     init_test_data(db)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
