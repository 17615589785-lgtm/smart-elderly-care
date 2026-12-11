"""
auth.py 账号认证路由
功能：老人注册登录、志愿者注册登录接口
"""
from flask import Blueprint, request, jsonify

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

@auth_bp.route("/elderly/register", methods=["POST"])
def elderly_register():
    """老人注册接口，密码bcrypt加盐，手机号唯一性校验"""
    req_data = request.get_json()
    # TODO 业务逻辑：参数校验、密码哈希、数据库插入
    return jsonify({"code":200, "msg":"老人注册接口","data":{}})


@auth_bp.route("/elderly/login", methods=["POST"])
def elderly_login():
    """老人登录接口，登录失败次数限制"""
    req_data = request.get_json()
    # TODO 账号密码校验、会话生成、错误次数计数
    return jsonify({"code":200, "msg":"老人登录接口","data":{}})


@auth_bp.route("/volunteer/register", methods=["POST"])
def volunteer_register():
    """志愿者注册接口"""
    req_data = request.get_json()
    # TODO 参数校验、保存志愿者账号
    return jsonify({"code":200, "msg":"志愿者注册接口","data":{}})


@auth_bp.route("/volunteer/login", methods=["POST"])
def volunteer_login():
    """志愿者登录接口"""
    req_data = request.get_json()
    # TODO 登录校验
    return jsonify({"code":200, "msg":"志愿者登录接口","data":{}})
