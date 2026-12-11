"""
models.py 数据库实体模型 Flask‑SQLAlchemy + MySQL
表：elderly、volunteer、admin、health_profile、service_order、alert_record
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

# 老人账号
class Elderly(db.Model):
    __tablename__ = "elderly"
    elderly_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), nullable=False)
    phone = db.Column(db.String(20), nullable=False, unique=True)
    address = db.Column(db.String(128))
    account = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    health_profile = db.relationship("HealthProfile", backref="elderly", uselist=False)
    service_orders = db.relationship("ServiceOrder", backref="elderly")
    alert_records = db.relationship("AlertRecord", backref="elderly")

# 志愿者账号
class Volunteer(db.Model):
    __tablename__ = "volunteer"
    volunteer_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    skill_type = db.Column(db.String(32))
    account = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    assign_orders = db.relationship("ServiceOrder", backref="volunteer")

#管理员
class Admin(db.Model):
    __tablename__ = "admin"
    admin_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    account = db.Column(db.String(32), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(16), nullable=False)

#健康档案 1对1老人
class HealthProfile(db.Model):
    __tablename__ = "health_profile"
    profile_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    elderly_id = db.Column(db.Integer, db.ForeignKey("elderly.elderly_id"), unique=True, nullable=False)
    medical_history = db.Column(db.Text)
    allergy_history = db.Column(db.Text)
    emergency_contact = db.Column(db.String(32), nullable=False)
    emergency_phone = db.Column(db.String(20), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

#服务工单
class ServiceOrder(db.Model):
    __tablename__ = "service_order"
    order_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    elderly_id = db.Column(db.Integer, db.ForeignKey("elderly.elderly_id"), nullable=False)
    volunteer_id = db.Column(db.Integer, db.ForeignKey("volunteer.volunteer_id"), nullable=True)
    service_type = db.Column(db.String(32), nullable=False)
    appoint_time = db.Column(db.DateTime, nullable=False)
    address = db.Column(db.String(128), nullable=False)
    remark = db.Column(db.String(256))
    status = db.Column(db.String(16), nullable=False) #pending_review / pending / assigned / finished / cancel
    review_result = db.Column(db.String(8))
    reject_reason = db.Column(db.String(128))
    feedback = db.Column(db.String(256))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def transition(self, target_status):
        """工单状态机迁移方法"""
        # TODO：实现状态流转校验逻辑
        pass

#告警记录表
class AlertRecord(db.Model):
    __tablename__ = "alert_record"
    alert_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    elderly_id = db.Column(db.Integer, db.ForeignKey("elderly.elderly_id"), nullable=False)
    alert_time = db.Column(db.DateTime, nullable=False, default=datetime.now)
    location = db.Column(db.String(128))
    handle_status = db.Column(db.String(16), nullable=False) #untreated / processed / mistrigger
    handle_note = db.Column(db.String(256))
