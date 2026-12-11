
"""
schemas.py 请求参数、输出响应模型
Flask marshmallow 做参数校验与脱敏DTO
"""
from marshmallow import Schema, fields


#老人注册入参
class ElderlyRegisterSchema(Schema):
    name = fields.String(required=True)
    phone = fields.String(required=True)
    account = fields.String(required=True)
    password = fields.String(required=True)

#登录入参
class LoginSchema(Schema):
    account = fields.String(required=True)
    password = fields.String(required=True)

#工单输出DTO，脱敏返回，不返回密码哈希
class ServiceOrderOutSchema(Schema):
    order_id = fields.Integer()
    service_type = fields.String()
    status = fields.String()
    appoint_time = fields.DateTime()
    feedback = fields.String()

#告警输出
class AlertRecordOutSchema(Schema):
    alert_id = fields.Integer()
    alert_time = fields.DateTime()
    handle_status = fields.String()
