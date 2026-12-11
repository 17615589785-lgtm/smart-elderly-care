from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

Base = declarative_base()

# 老人表：健康档案、慢性病、紧急联系人
class Elder(Base):
    __tablename__ = "elder"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    hashed_pwd = Column(String(200), nullable=False)
    chronic_disease = Column(Text, nullable=True)
    health_note = Column(Text, nullable=True)
    emergency_contact = Column(String(50), nullable=True)
    emergency_phone = Column(String(20), nullable=True)
    create_time = Column(DateTime, default=datetime.now)

# 志愿者表
class Volunteer(Base):
    __tablename__ = "volunteer"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    hashed_pwd = Column(String(200), nullable=False)
    create_time = Column(DateTime, default=datetime.now)

# 管理员表
class Admin(Base):
    __tablename__ = "admin"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, nullable=False)
    name = Column(String(50), nullable=False)
    hashed_pwd = Column(String(200), nullable=False)
    create_time = Column(DateTime, default=datetime.now)

# 工单表
class Order(Base):
    __tablename__ = "order"
    id = Column(Integer, primary_key=True, index=True)
    elder_id = Column(Integer, nullable=False)
    volunteer_id = Column(Integer, nullable=True)
    title = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    # 状态：pending待审核、assigned已分配、finished已完成、cancel驳回
    status = Column(String(20), default="pending")
    audit_time = Column(DateTime, nullable=True)
    finish_time = Column(DateTime, nullable=True)
    finish_remark = Column(Text, nullable=True)
    create_time = Column(DateTime, default=datetime.now)

# 紧急告警表
class Alarm(Base):
    __tablename__ = "alarm"
    id = Column(Integer, primary_key=True, index=True)
    elder_id = Column(Integer, nullable=False)
    remark = Column(Text, nullable=True)
    status = Column(String(20), default="pending")
    create_time = Column(DateTime, default=datetime.now)

# 数据库初始化（SQLite）
SQLALCHEMY_DATABASE_URL = "sqlite:///./smart_elder.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)
