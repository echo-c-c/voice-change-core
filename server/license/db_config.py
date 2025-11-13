"""
数据库配置和连接池管理
"""
import pymysql
import json
import os
import time
from typing import Optional
from contextlib import contextmanager
from pymysql.cursors import DictCursor

# 获取配置文件路径
CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'config.json')

# 加载配置
with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
    config = json.load(f)

DB_CONFIG = config['database']


class DatabasePool:
    """数据库连接池管理"""
    
    _instance = None
    _pool = []
    _pool_size = DB_CONFIG.get('pool_size', 10)
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_connection(self) -> pymysql.Connection:
        """获取数据库连接"""
        # 不再使用连接池，每次都创建新连接，避免连接失效问题
        # 这对于远程数据库连接尤其重要
        max_retries = 3
        retry_delay = 1  # 秒
        
        for attempt in range(max_retries):
            try:
                conn = pymysql.connect(
                    host=DB_CONFIG['host'],
                    port=DB_CONFIG['port'],
                    user=DB_CONFIG['user'],
                    password=DB_CONFIG['password'],
                    database=DB_CONFIG['database'],
                    charset=DB_CONFIG['charset'],
                    cursorclass=DictCursor,
                    autocommit=False,
                    connect_timeout=10,  # 连接超时10秒
                    read_timeout=60,     # 读取超时60秒
                    write_timeout=60     # 写入超时60秒
                )
                
                # 设置MySQL连接参数，保持连接活跃
                cursor = conn.cursor()
                try:
                    # 设置wait_timeout和interactive_timeout（如果允许）
                    cursor.execute("SET SESSION wait_timeout = 28800")  # 8小时
                    cursor.execute("SET SESSION interactive_timeout = 28800")  # 8小时
                    cursor.close()
                except:
                    pass  # 如果设置失败，继续使用默认值
                
                return conn
                
            except pymysql.Error as e:
                error_code = e.args[0] if e.args else 0
                
                # 如果是连接错误（2003）或查询中断（2013），且不是最后一次尝试，则重试
                if attempt < max_retries - 1 and error_code in (2003, 2013):
                    print(f"[警告] 数据库连接失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                    time.sleep(retry_delay)
                    retry_delay *= 2  # 指数退避
                    continue
                
                # 其他错误或最后一次尝试，抛出异常
                error_msg = f"数据库连接失败: {e}\n"
                error_msg += f"请检查以下配置:\n"
                error_msg += f"  - 数据库主机: {DB_CONFIG['host']}:{DB_CONFIG['port']}\n"
                error_msg += f"  - 数据库用户: {DB_CONFIG['user']}\n"
                error_msg += f"  - 数据库名称: {DB_CONFIG['database']}\n"
                error_msg += f"\n常见问题排查:\n"
                error_msg += f"  1. MySQL服务器是否允许远程连接？\n"
                error_msg += f"  2. 防火墙是否开放3306端口？\n"
                error_msg += f"  3. MySQL bind-address配置是否正确？\n"
                error_msg += f"  4. 数据库用户是否有远程访问权限？\n"
                if error_code == 2013:
                    error_msg += f"\n特别提示（错误2013）：\n"
                    error_msg += f"  连接在查询过程中断开，可能是：\n"
                    error_msg += f"  - MySQL wait_timeout设置过短\n"
                    error_msg += f"  - 网络不稳定\n"
                    error_msg += f"  - 建议在MySQL服务器上执行：\n"
                    error_msg += f"    SET GLOBAL wait_timeout = 28800;\n"
                    error_msg += f"    SET GLOBAL interactive_timeout = 28800;\n"
                raise ConnectionError(error_msg)
    
    def return_connection(self, conn: pymysql.Connection):
        """归还连接到池（现在直接关闭连接）"""
        # 每次都关闭连接，避免连接失效问题
        try:
            conn.close()
        except:
            pass
    
    def close_all(self):
        """关闭所有连接"""
        while self._pool:
            conn = self._pool.pop()
            try:
                conn.close()
            except:
                pass


@contextmanager
def get_db_connection():
    """
    获取数据库连接的上下文管理器
    
    使用示例：
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM licenses")
        results = cursor.fetchall()
    """
    pool = DatabasePool()
    conn = pool.get_connection()
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        pool.return_connection(conn)


def execute_query(query: str, params: tuple = None, fetch_one: bool = False):
    """
    执行查询并返回结果
    
    Args:
        query: SQL查询语句
        params: 查询参数
        fetch_one: 是否只返回一条记录
    
    Returns:
        查询结果（字典或字典列表）
    """
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            if fetch_one:
                return cursor.fetchone()
            return cursor.fetchall()
    except Exception as e:
        # 记录详细的错误信息
        error_msg = str(e)
        print(f"[数据库错误] 查询失败: {error_msg}")
        print(f"  SQL: {query}")
        print(f"  参数: {params}")
        raise  # 重新抛出异常，让调用者处理


def execute_insert(query: str, params: tuple = None) -> int:
    """
    执行插入操作并返回插入的ID
    
    Args:
        query: SQL插入语句
        params: 插入参数
    
    Returns:
        插入记录的ID
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return cursor.lastrowid


def execute_update(query: str, params: tuple = None) -> int:
    """
    执行更新或删除操作并返回影响的行数
    
    Args:
        query: SQL更新/删除语句
        params: 参数
    
    Returns:
        影响的行数
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        affected_rows = cursor.execute(query, params)
        return affected_rows


def init_database():
    """初始化数据库（执行database.sql）"""
    sql_file = os.path.join(os.path.dirname(__file__), 'database.sql')
    
    if not os.path.exists(sql_file):
        print(f"警告: 未找到数据库初始化文件 {sql_file}")
        return False
    
    try:
        # 读取SQL文件
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割多个SQL语句
        statements = sql_content.split(';')
        
        # 连接数据库（不指定database，用于创建数据库）
        conn = pymysql.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            charset=DB_CONFIG['charset']
        )
        
        cursor = conn.cursor()
        
        # 执行每个SQL语句
        for statement in statements:
            statement = statement.strip()
            if statement:
                try:
                    cursor.execute(statement)
                    conn.commit()
                except Exception as e:
                    print(f"执行SQL语句出错: {e}")
                    print(f"语句: {statement[:100]}...")
        
        cursor.close()
        conn.close()
        
        print("[OK] Database initialized successfully")
        return True
        
    except Exception as e:
        print(f"[ERROR] Database initialization failed: {e}")
        return False


if __name__ == '__main__':
    # 测试数据库连接
    print("Testing database connection...")
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"[OK] Database connected: MySQL {version}")
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")

