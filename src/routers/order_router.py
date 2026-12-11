
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from src.db.session import get_db
from src.models.order import Order
from src.models.volunteer import Volunteer

router = APIRouter(prefix="/order", tags=["养老工单"])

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

# 老人提交工单，初始状态 pending
@router.post("/submit")
def submit_order(req: OrderCreate, db: Session = Depends(get_db)):
    new_order = Order(
        elder_id=req.elder_id,
        title=req.title,
        content=req.content,
        status="pending",
        create_time=datetime.now()
    )
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    return {"msg": "工单提交成功", "data": new_order}

# 管理员审核：pending 才允许审核，通过进入 assigned，驳回 cancel
@router.post("/audit")
def audit_order(req: OrderAudit, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if order.status != "pending":
        raise HTTPException(status_code=400, detail="只有待审核工单可以审核")

    if req.pass_flag:
        order.status = "assigned"
    else:
        order.status = "cancel"
    order.audit_time = datetime.now()
    db.commit()
    return {"msg": "审核完成", "status": order.status}

# 分配志愿者（这里简化：审核通过后 assigned 状态，绑定志愿者）
@router.post("/assign")
def assign_volunteer(req: OrderAssign, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == req.order_id).first()
    volunteer = db.query(Volunteer).filter(Volunteer.id == req.volunteer_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if not volunteer:
        raise HTTPException(status_code=404, detail="志愿者不存在")
    if order.status != "assigned":
        raise HTTPException(status_code=400, detail="仅已审核通过工单可以分配志愿者")

    order.volunteer_id = req.volunteer_id
    db.commit()
    return {"msg": "志愿者分配成功"}

# 志愿者完成工单，更新为 finished，填写备注
@router.post("/finish")
def finish_order(req: OrderFinish, db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="工单不存在")
    if order.status != "assigned":
        raise HTTPException(status_code=400, detail="只有已分配工单才能标记完成")

    order.status = "finished"
    order.finish_remark = req.remark
    order.finish_time = datetime.now()
    db.commit()
    return {"msg": "工单已标记完成"}

# 查询全部工单（管理员）
@router.get("/list")
def list_order(db: Session = Depends(get_db)):
    order_list = db.query(Order).order_by(Order.create_time.desc()).all()
    return {"data": order_list}
