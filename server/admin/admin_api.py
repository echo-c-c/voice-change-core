"""
管理后台API
基于Flask实现Web管理界面
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
from flask_cors import CORS
import json
import os
import sys

# 添加父目录到路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from license.db_config import execute_query, execute_insert, execute_update
from license.crypto_utils import generate_license_key, hash_password
from auth import login_required, authenticate_admin, get_admin_info

# 加载配置
CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'license', 'config.json')
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

# 创建Flask应用
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
app.secret_key = config['admin_server']['secret_key']

# CORS配置
CORS(app)


# ============ 前端页面路由 ============

@app.route('/')
def index():
    """首页 - 重定向到仪表盘"""
    if 'admin_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        admin_id = authenticate_admin(username, password)
        if admin_id:
            session['admin_id'] = admin_id
            session['username'] = username
            return jsonify({'success': True, 'message': '登录成功'})
        else:
            return jsonify({'success': False, 'message': '用户名或密码错误'}), 401
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """登出"""
    session.clear()
    return redirect(url_for('login'))


@app.route('/dashboard')
@login_required
def dashboard():
    """仪表盘"""
    return render_template('dashboard.html', username=session.get('username'))


@app.route('/licenses')
@login_required
def licenses_page():
    """授权码管理页面"""
    return render_template('licenses.html', username=session.get('username'))


@app.route('/devices')
@login_required
def devices_page():
    """设备管理页面"""
    return render_template('devices.html', username=session.get('username'))


@app.route('/logs')
@login_required
def logs_page():
    """日志查询页面"""
    return render_template('logs.html', username=session.get('username'))


@app.route('/settings')
@login_required
def settings_page():
    """系统设置页面"""
    return render_template('settings.html', username=session.get('username'))


# ============ API端点 ============

@app.route('/admin/api/stats')
@login_required
def get_stats():
    """获取统计数据"""
    try:
        # 总授权码数
        total_licenses = execute_query(
            "SELECT COUNT(*) as count FROM licenses",
            fetch_one=True
        )['count']
        
        # 激活的授权码数
        active_licenses = execute_query(
            "SELECT COUNT(*) as count FROM licenses WHERE is_active = TRUE",
            fetch_one=True
        )['count']
        
        # 总设备数
        total_devices = execute_query(
            "SELECT COUNT(*) as count FROM device_bindings",
            fetch_one=True
        )['count']
        
        # 在线设备数
        online_devices = execute_query(
            "SELECT COUNT(*) as count FROM device_bindings WHERE is_online = TRUE",
            fetch_one=True
        )['count']
        
        # 今日验证次数
        today_validations = execute_query(
            """SELECT COUNT(*) as count FROM validation_logs 
            WHERE DATE(created_at) = CURDATE()""",
            fetch_one=True
        )['count']
        
        return jsonify({
            'total_licenses': total_licenses,
            'active_licenses': active_licenses,
            'total_devices': total_devices,
            'online_devices': online_devices,
            'today_validations': today_validations
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/licenses', methods=['GET'])
@login_required
def get_licenses():
    """获取授权码列表（分页）"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page
        
        # 获取授权码列表
        licenses = execute_query(
            """SELECT l.*, 
            (SELECT COUNT(*) FROM device_bindings WHERE license_id = l.id) as device_count
            FROM licenses l
            ORDER BY l.created_at DESC
            LIMIT %s OFFSET %s""",
            (per_page, offset)
        )
        
        # 获取总数
        total = execute_query(
            "SELECT COUNT(*) as count FROM licenses",
            fetch_one=True
        )['count']
        
        # 转换日期格式
        for lic in licenses:
            lic['created_at'] = lic['created_at'].isoformat() if lic['created_at'] else None
            lic['expires_at'] = lic['expires_at'].isoformat() if lic['expires_at'] else None
        
        return jsonify({
            'licenses': licenses,
            'total': total,
            'page': page,
            'per_page': per_page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/licenses', methods=['POST'])
@login_required
def create_license():
    """生成新授权码（支持精确到分钟的时效）"""
    try:
        data = request.get_json()
        
        license_key = generate_license_key()
        product_type = data.get('product_type', 'standard')
        max_devices = int(data.get('max_devices', 1))
        notes = data.get('notes', '')
        
        # 支持多种时效格式
        expires_at = None
        
        # 格式1：YYYY-MM-DD HH:MM（精确到分钟）
        expires_datetime = data.get('expires_datetime')
        if expires_datetime:
            from datetime import datetime
            try:
                expires_at = datetime.strptime(expires_datetime, '%Y-%m-%d %H:%M')
            except ValueError:
                return jsonify({'error': 'Invalid datetime format, use YYYY-MM-DD HH:MM'}), 400
        
        # 格式2：expires_days（兼容旧格式）
        elif 'expires_days' in data and data['expires_days']:
            from datetime import datetime, timedelta
            expires_at = datetime.now() + timedelta(days=int(data['expires_days']))
        
        # 插入数据库
        license_id = execute_insert(
            """INSERT INTO licenses 
            (license_key, product_type, max_devices, expires_at, notes) 
            VALUES (%s, %s, %s, %s, %s)""",
            (license_key, product_type, max_devices, expires_at, notes)
        )
        
        return jsonify({
            'success': True,
            'license_id': license_id,
            'license_key': license_key,
            'expires_at': expires_at.isoformat() if expires_at else None
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/licenses/<int:license_id>', methods=['PUT'])
@login_required
def update_license(license_id):
    """更新授权信息（支持修改过期时间）"""
    try:
        data = request.get_json()
        
        is_active = data.get('is_active')
        notes = data.get('notes')
        expires_datetime = data.get('expires_datetime')
        
        if is_active is not None:
            execute_update(
                "UPDATE licenses SET is_active = %s WHERE id = %s",
                (is_active, license_id)
            )
        
        if notes is not None:
            execute_update(
                "UPDATE licenses SET notes = %s WHERE id = %s",
                (notes, license_id)
            )
        
        if expires_datetime is not None:
            # 如果传入空字符串，设置为永久
            if expires_datetime == '':
                execute_update(
                    "UPDATE licenses SET expires_at = NULL, expire_notified = FALSE WHERE id = %s",
                    (license_id,)
                )
            else:
                from datetime import datetime
                try:
                    expires_at = datetime.strptime(expires_datetime, '%Y-%m-%d %H:%M')
                    execute_update(
                        "UPDATE licenses SET expires_at = %s, expire_notified = FALSE WHERE id = %s",
                        (expires_at, license_id)
                    )
                except ValueError:
                    return jsonify({'error': 'Invalid datetime format, use YYYY-MM-DD HH:MM'}), 400
        
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/licenses/<int:license_id>', methods=['DELETE'])
@login_required
def delete_license(license_id):
    """删除授权码"""
    try:
        execute_update("DELETE FROM licenses WHERE id = %s", (license_id,))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/licenses/expiring', methods=['GET'])
@login_required
def get_expiring_licenses():
    """获取即将过期的授权码（24小时内）"""
    try:
        from datetime import datetime, timedelta
        
        # 24小时后的时间
        cutoff_time = datetime.now() + timedelta(hours=24)
        
        licenses = execute_query(
            """SELECT l.*, 
            (SELECT COUNT(*) FROM device_bindings WHERE license_id = l.id) as device_count
            FROM licenses l
            WHERE l.expires_at IS NOT NULL 
            AND l.expires_at <= %s 
            AND l.expires_at > NOW()
            AND l.is_active = TRUE
            ORDER BY l.expires_at ASC""",
            (cutoff_time,)
        )
        
        # 转换日期格式
        for lic in licenses:
            lic['created_at'] = lic['created_at'].isoformat() if lic['created_at'] else None
            lic['expires_at'] = lic['expires_at'].isoformat() if lic['expires_at'] else None
        
        return jsonify({
            'licenses': licenses,
            'count': len(licenses)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/devices', methods=['GET'])
@login_required
def get_devices():
    """获取设备列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        offset = (page - 1) * per_page
        
        devices = execute_query(
            """SELECT d.*, l.license_key 
            FROM device_bindings d
            LEFT JOIN licenses l ON d.license_id = l.id
            ORDER BY d.last_validated_at DESC
            LIMIT %s OFFSET %s""",
            (per_page, offset)
        )
        
        total = execute_query(
            "SELECT COUNT(*) as count FROM device_bindings",
            fetch_one=True
        )['count']
        
        # 转换日期格式
        for dev in devices:
            dev['first_activated_at'] = dev['first_activated_at'].isoformat() if dev['first_activated_at'] else None
            dev['last_validated_at'] = dev['last_validated_at'].isoformat() if dev['last_validated_at'] else None
            dev['offline_expires_at'] = dev['offline_expires_at'].isoformat() if dev['offline_expires_at'] else None
        
        return jsonify({
            'devices': devices,
            'total': total,
            'page': page,
            'per_page': per_page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/devices/<int:device_id>', methods=['DELETE'])
@login_required
def delete_device(device_id):
    """强制解绑设备"""
    try:
        execute_update("DELETE FROM device_bindings WHERE id = %s", (device_id,))
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/logs', methods=['GET'])
@login_required
def get_logs():
    """获取验证日志"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        offset = (page - 1) * per_page
        action = request.args.get('action')
        result = request.args.get('result')
        
        # 构建查询条件
        where_clauses = []
        params = []
        
        if action:
            where_clauses.append("action = %s")
            params.append(action)
        
        if result:
            where_clauses.append("result = %s")
            params.append(result)
        
        where_sql = " WHERE " + " AND ".join(where_clauses) if where_clauses else ""
        
        logs = execute_query(
            f"""SELECT v.*, l.license_key 
            FROM validation_logs v
            LEFT JOIN licenses l ON v.license_id = l.id
            {where_sql}
            ORDER BY v.created_at DESC
            LIMIT %s OFFSET %s""",
            tuple(params + [per_page, offset])
        )
        
        total = execute_query(
            f"SELECT COUNT(*) as count FROM validation_logs {where_sql}",
            tuple(params) if params else None,
            fetch_one=True
        )['count']
        
        # 转换日期格式
        for log in logs:
            log['created_at'] = log['created_at'].isoformat() if log['created_at'] else None
        
        return jsonify({
            'logs': logs,
            'total': total,
            'page': page,
            'per_page': per_page
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ============ 系统设置API ============

@app.route('/admin/api/system-settings', methods=['GET'])
@login_required
def get_system_settings():
    """获取系统配置"""
    try:
        settings = execute_query(
            "SELECT * FROM system_settings ORDER BY id"
        )
        
        # 转换为字典格式
        settings_dict = {}
        for setting in settings:
            settings_dict[setting['setting_key']] = {
                'value': setting['setting_value'],
                'type': setting['setting_type'],
                'description': setting['description']
            }
        
        return jsonify({
            'success': True,
            'settings': settings_dict
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/admin/api/system-settings', methods=['PUT'])
@login_required
def update_system_settings():
    """更新系统配置"""
    try:
        data = request.get_json()
        app_name = data.get('app_name')
        
        if app_name:
            execute_update(
                """INSERT INTO system_settings (setting_key, setting_value, setting_type, description) 
                VALUES ('app_name', %s, 'string', '系统显示名称')
                ON DUPLICATE KEY UPDATE setting_value = %s""",
                (app_name, app_name)
            )
        
        return jsonify({'success': True, 'message': '配置更新成功'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    host = config['admin_server']['host']
    port = config['admin_server']['port']
    
    print("=" * 60)
    print("Voice Changer 管理后台")
    print("=" * 60)
    print(f"访问地址: http://{host}:{port}")
    print(f"默认账号: admin / admin123")
    print("=" * 60)
    
    app.run(host=host, port=port, debug=True)

