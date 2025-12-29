"""
MySQL 操作 MCP 服务器
提供 MySQL 数据库的完整操作功能，包括连接、创建表、查看表、查看表结构、增删改查等
"""

from mcp.server.fastmcp import FastMCP
from typing import List, Optional, Dict, Any
import os
import json
import mysql.connector
from mysql.connector import Error, pooling

# 尝试加载 .env 文件（如果存在）
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # 如果没有安装 python-dotenv，跳过加载
    pass

# 创建 MCP 服务器
mcp = FastMCP("MySQL", json_response=True)

# 连接池配置
connection_pool: Optional[pooling.MySQLConnectionPool] = None


def get_db_config() -> Dict[str, Any]:
    """
    从环境变量获取数据库配置
    
    Returns:
        数据库配置字典
    """
    return {
        'host': os.getenv('MYSQL_HOST', 'localhost'),
        'port': int(os.getenv('MYSQL_PORT', '3306')),
        'user': os.getenv('MYSQL_USER', 'root'),
        'password': os.getenv('MYSQL_PASSWORD', ''),
        'database': os.getenv('MYSQL_DATABASE', ''),
        'charset': os.getenv('MYSQL_CHARSET', 'utf8mb4'),
        'collation': os.getenv('MYSQL_COLLATION', 'utf8mb4_unicode_ci')
    }


def get_connection(custom_config: Optional[Dict[str, Any]] = None):
    """
    获取数据库连接
    
    Args:
        custom_config: 自定义配置字典，包含 host, port, user, password, database
    
    Returns:
        MySQL 连接对象
    """
    if custom_config:
        config = custom_config.copy()
        if 'charset' not in config:
            config['charset'] = 'utf8mb4'
        if 'collation' not in config:
            config['collation'] = 'utf8mb4_unicode_ci'
        return mysql.connector.connect(**config)
    else:
        config = get_db_config()
        return mysql.connector.connect(**config)


def execute_query(connection, query: str, params: Optional[tuple] = None, fetch: bool = True) -> Dict[str, Any]:
    """
    执行 SQL 查询
    
    Args:
        connection: 数据库连接
        query: SQL 查询语句
        params: 查询参数（可选）
        fetch: 是否获取结果
    
    Returns:
        查询结果字典
    """
    try:
        cursor = connection.cursor(dictionary=True)
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        result = {
            'success': True,
            'message': '操作成功'
        }
        
        if fetch:
            rows = cursor.fetchall()
            result['data'] = rows
            result['row_count'] = len(rows)
        else:
            connection.commit()
            result['affected_rows'] = cursor.rowcount
        
        cursor.close()
        return result
    except Error as e:
        return {
            'success': False,
            'message': f'数据库错误: {str(e)}',
            'error_code': e.errno
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'发生错误: {str(e)}'
        }


@mcp.tool()
def connect_db(
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    charset: str = "utf8mb4"
) -> str:
    """
    连接 MySQL 数据库
    
    Args:
        host: 数据库主机地址
        port: 数据库端口（默认 3306）
        user: 数据库用户名
        password: 数据库密码
        database: 数据库名称
        charset: 字符集（默认 utf8mb4）
    
    Returns:
        连接结果信息
    """
    try:
        config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': charset
        }
        conn = get_connection(custom_config=config)
        conn.close()
        return f"✅ 数据库连接成功！主机: {host}:{port}, 数据库: {database}"
    except Error as e:
        return f"❌ 数据库连接失败: {str(e)}"
    except Exception as e:
        return f"❌ 发生错误: {str(e)}"


@mcp.tool()
def list_tables(database: Optional[str] = None) -> str:
    """
    列出数据库中的所有表
    
    Args:
        database: 数据库名称（可选，如果不提供则使用配置中的数据库）
    
    Returns:
        表列表（JSON 格式）
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = "SHOW TABLES"
        result = execute_query(conn, query)
        conn.close()
        
        if result['success']:
            tables = [list(row.values())[0] for row in result['data']]
            return json.dumps({
                'success': True,
                'database': database or get_db_config().get('database', ''),
                'tables': tables,
                'count': len(tables)
            }, indent=2, ensure_ascii=False)
        else:
            return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'发生错误: {str(e)}'
        }, indent=2, ensure_ascii=False)


@mcp.tool()
def describe_table(table_name: str, database: Optional[str] = None) -> str:
    """
    查看表结构
    
    Args:
        table_name: 表名
        database: 数据库名称（可选）
    
    Returns:
        表结构信息（JSON 格式）
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = f"DESCRIBE `{table_name}`"
        result = execute_query(conn, query)
        
        if result['success']:
            # 获取表的创建语句
            create_query = f"SHOW CREATE TABLE `{table_name}`"
            create_result = execute_query(conn, create_query)
            
            table_info = {
                'success': True,
                'table_name': table_name,
                'database': database or get_db_config().get('database', ''),
                'columns': result['data'],
                'column_count': len(result['data'])
            }
            
            if create_result['success'] and create_result['data']:
                table_info['create_statement'] = create_result['data'][0].get('Create Table', '')
            
            conn.close()
            return json.dumps(table_info, indent=2, ensure_ascii=False)
        else:
            conn.close()
            return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'发生错误: {str(e)}'
        }, indent=2, ensure_ascii=False)


@mcp.tool()
def create_table(
    table_name: str,
    columns: str,
    database: Optional[str] = None,
    engine: str = "InnoDB",
    charset: str = "utf8mb4",
    collation: str = "utf8mb4_unicode_ci"
) -> str:
    """
    创建表
    
    Args:
        table_name: 表名
        columns: 列定义（SQL 格式，如 "id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL"）
        database: 数据库名称（可选）
        engine: 存储引擎（默认 InnoDB）
        charset: 字符集（默认 utf8mb4）
        collation: 排序规则（默认 utf8mb4_unicode_ci）
    
    Returns:
        创建结果信息
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = f"""
        CREATE TABLE IF NOT EXISTS `{table_name}` (
            {columns}
        ) ENGINE={engine} DEFAULT CHARSET={charset} COLLATE={collation}
        """
        
        result = execute_query(conn, query, fetch=False)
        conn.close()
        
        if result['success']:
            return f"✅ 表 '{table_name}' 创建成功！"
        else:
            return f"❌ 创建表失败: {result['message']}"
    except Exception as e:
        return f"❌ 发生错误: {str(e)}"


@mcp.tool()
def select_data(
    table_name: str,
    columns: str = "*",
    where: Optional[str] = None,
    order_by: Optional[str] = None,
    limit: Optional[int] = None,
    offset: Optional[int] = None,
    database: Optional[str] = None
) -> str:
    """
    查询数据
    
    Args:
        table_name: 表名
        columns: 要查询的列（默认 "*"，可以是 "id, name, age" 或 "*"）
        where: WHERE 条件（可选，如 "age > 18"）
        order_by: 排序条件（可选，如 "id DESC"）
        limit: 限制返回行数（可选）
        offset: 偏移量（可选，需要配合 limit 使用）
        database: 数据库名称（可选）
    
    Returns:
        查询结果（JSON 格式）
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = f"SELECT {columns} FROM `{table_name}`"
        
        if where:
            query += f" WHERE {where}"
        
        if order_by:
            query += f" ORDER BY {order_by}"
        
        if limit:
            query += f" LIMIT {limit}"
            if offset:
                query += f" OFFSET {offset}"
        
        result = execute_query(conn, query)
        conn.close()
        
        if result['success']:
            return json.dumps({
                'success': True,
                'table': table_name,
                'row_count': result['row_count'],
                'data': result['data']
            }, indent=2, ensure_ascii=False, default=str)
        else:
            return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'发生错误: {str(e)}'
        }, indent=2, ensure_ascii=False)


@mcp.tool()
def insert_data(
    table_name: str,
    data: str,
    database: Optional[str] = None
) -> str:
    """
    插入数据
    
    Args:
        table_name: 表名
        data: 要插入的数据（JSON 格式，如 '{"name": "张三", "age": 25}' 或 '[{"name": "张三", "age": 25}, {"name": "李四", "age": 30}]'）
        database: 数据库名称（可选）
    
    Returns:
        插入结果信息
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        # 解析 JSON 数据
        data_obj = json.loads(data)
        if not isinstance(data_obj, list):
            data_obj = [data_obj]
        
        if not data_obj:
            return "❌ 数据为空"
        
        # 获取列名
        columns = list(data_obj[0].keys())
        columns_str = ', '.join([f"`{col}`" for col in columns])
        placeholders = ', '.join(['%s'] * len(columns))
        
        query = f"INSERT INTO `{table_name}` ({columns_str}) VALUES ({placeholders})"
        
        # 准备数据
        values_list = []
        for item in data_obj:
            values = [item.get(col) for col in columns]
            values_list.append(tuple(values))
        
        cursor = conn.cursor()
        cursor.executemany(query, values_list)
        conn.commit()
        affected_rows = cursor.rowcount
        cursor.close()
        conn.close()
        
        return f"✅ 成功插入 {affected_rows} 条记录到表 '{table_name}'"
    except json.JSONDecodeError as e:
        return f"❌ JSON 解析失败: {str(e)}"
    except Error as e:
        return f"❌ 数据库错误: {str(e)}"
    except Exception as e:
        return f"❌ 发生错误: {str(e)}"


@mcp.tool()
def update_data(
    table_name: str,
    set_clause: str,
    where: str,
    database: Optional[str] = None
) -> str:
    """
    更新数据
    
    Args:
        table_name: 表名
        set_clause: SET 子句（如 "name = '李四', age = 30"）
        where: WHERE 条件（如 "id = 1"）
        database: 数据库名称（可选）
    
    Returns:
        更新结果信息
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = f"UPDATE `{table_name}` SET {set_clause} WHERE {where}"
        
        result = execute_query(conn, query, fetch=False)
        conn.close()
        
        if result['success']:
            return f"✅ 成功更新 {result['affected_rows']} 条记录"
        else:
            return f"❌ 更新失败: {result['message']}"
    except Exception as e:
        return f"❌ 发生错误: {str(e)}"


@mcp.tool()
def delete_data(
    table_name: str,
    where: str,
    database: Optional[str] = None
) -> str:
    """
    删除数据
    
    Args:
        table_name: 表名
        where: WHERE 条件（如 "id = 1" 或 "age < 18"）
        database: 数据库名称（可选）
    
    Returns:
        删除结果信息
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        query = f"DELETE FROM `{table_name}` WHERE {where}"
        
        result = execute_query(conn, query, fetch=False)
        conn.close()
        
        if result['success']:
            return f"✅ 成功删除 {result['affected_rows']} 条记录"
        else:
            return f"❌ 删除失败: {result['message']}"
    except Exception as e:
        return f"❌ 发生错误: {str(e)}"


@mcp.tool()
def execute_sql(
    sql: str,
    database: Optional[str] = None,
    fetch: bool = True
) -> str:
    """
    执行自定义 SQL 语句
    
    Args:
        sql: SQL 语句
        database: 数据库名称（可选）
        fetch: 是否获取结果（对于 SELECT 查询应设为 true，对于 INSERT/UPDATE/DELETE 应设为 false）
    
    Returns:
        执行结果（JSON 格式）
    """
    try:
        conn = get_connection()
        if database:
            conn.database = database
        
        result = execute_query(conn, sql, fetch=fetch)
        conn.close()
        
        return json.dumps(result, indent=2, ensure_ascii=False, default=str)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'发生错误: {str(e)}'
        }, indent=2, ensure_ascii=False)


@mcp.tool()
def list_databases() -> str:
    """
    列出所有数据库
    
    Returns:
        数据库列表（JSON 格式）
    """
    try:
        conn = get_connection()
        query = "SHOW DATABASES"
        result = execute_query(conn, query)
        conn.close()
        
        if result['success']:
            databases = [list(row.values())[0] for row in result['data']]
            # 过滤掉系统数据库
            user_databases = [db for db in databases if db not in ['information_schema', 'performance_schema', 'mysql', 'sys']]
            return json.dumps({
                'success': True,
                'databases': user_databases,
                'count': len(user_databases)
            }, indent=2, ensure_ascii=False)
        else:
            return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return json.dumps({
            'success': False,
            'message': f'发生错误: {str(e)}'
        }, indent=2, ensure_ascii=False)


# 运行服务器
if __name__ == "__main__":
    print("🗄️  MySQL 操作 MCP 服务器启动中...")
    print("可用工具:")
    print("  - connect_db: 连接数据库")
    print("  - list_databases: 列出所有数据库")
    print("  - list_tables: 列出数据库中的所有表")
    print("  - describe_table: 查看表结构")
    print("  - create_table: 创建表")
    print("  - select_data: 查询数据")
    print("  - insert_data: 插入数据")
    print("  - update_data: 更新数据")
    print("  - delete_data: 删除数据")
    print("  - execute_sql: 执行自定义 SQL 语句")
    mcp.run(transport="stdio")

