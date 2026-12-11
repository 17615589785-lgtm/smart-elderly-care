"""
alert.py 紧急求助告警模块路由
UC11：一键紧急求助SOS、管理员查询告警列表
"""
from flask import Blueprint, request, jsonify

alert_bp = Blueprint("alert", __name__, url_prefix="/api/alert")


@alert_bp.route("/sos", methods=["POST"])
def sos_trigger():
    """老人一键紧急求助，生成告警记录；数据库异常前端本地暂存"""
    req_data = request.get_json()
    # TODO：获取登录老人id；保存alert_time、location；异常捕获
    return jsonify({"code":200, "msg":"紧急求助告警已受理","alert_id":1})


@alert_bp.route("/list", methods=["GET"])
def alert_list():
    """管理员查看全部告警记录接口，权限校验"""
    # TODO：管理员权限拦截；分页查询告警记录
    return jsonify({"code":200, "msg":"告警列表","data":[]})
