from pydantic import BaseModel, Field
from typing import Optional

# 认证相关
class RegisterElder(BaseModel):
    phone: str
    password: str
    name: str

class LoginForm(BaseModel):
    phone: str
    password: str

# 工单
class OrderCreate(BaseModel):
    elder_id: int
    title: str
    content: str

class OrderAudit(BaseModel):
    order_id: int
    pass_flag: bool

class OrderAssign(BaseModel):
    order_id: int
    volunteer_id: int

class OrderFinish(BaseModel):
    order_id: int
    remark: str

# 告警
class AlarmCreate(BaseModel):
    elder_id: int
    remark: Optional[str] = None

# 老人健康档案
class ElderHealthUpdate(BaseModel):
    chronic_disease: Optional[str] = None
    health_note: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None
