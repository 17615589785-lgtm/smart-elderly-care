"""
order_admin.py 管理员工单查询接口
管理员分页查询全部工单，字段脱敏输出，角色权限校验
"""
from flask import Blueprint, request, jsonify

order_admin_bp = Blueprint("order_admin", __name__, url_prefix="/api/admin/order")


@order_admin_bp.route("/list", methods=["GET"])
def admin_get_order_list():
    """管理员查询全部工单，支持status筛选、分页，敏感信息脱敏"""
    page = request.args.get("page", 1, type=int)
    page_size = request.args.get("page_size",10,type=int)
    status_filter = request.args.get("status")
    # TODO 管理员权限校验；数据库分页查询；DTO脱敏输出
    return jsonify({
        "code": 200,
        "msg": "查询成功",
        "data":{"total":0,"page":page,"page_size":page_size,"items":[]}
    })
