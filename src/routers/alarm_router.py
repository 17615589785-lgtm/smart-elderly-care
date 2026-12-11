
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from src.db.session import get_db
from src.models.alarm import Alarm
from src.models.elder import Elder
from src.schemas.alarm import AlarmCreate

router = APIRouter(prefix="/alarm", tags=["紧急告警"])

@router.post("/create")
def create_alarm(alarm_info: AlarmCreate, db: Session = Depends(get_db)):
    # 校验老人是否存在
    elder = db.query(Elder).filter(Elder.id == alarm_info.elder_id).first()
    if not elder:
        raise HTTPException(status_code=404, detail="老人不存在")

    new_alarm = Alarm(
        elder_id=alarm_info.elder_id,
        remark=alarm_info.remark,
        status="pending",
        create_time=datetime.now()
    )
    db.add(new_alarm)
    db.commit()
    db.refresh(new_alarm)
    return {"msg": "紧急求助告警已提交", "data": new_alarm}

@router.get("/list")
def get_alarm_list(db: Session = Depends(get_db)):
    alarm_list = db.query(Alarm).order_by(Alarm.create_time.desc()).all()
    return {"data": alarm_list}
