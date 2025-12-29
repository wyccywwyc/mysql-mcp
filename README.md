# 🗄️ MySQL 操作 MCP 服务器

基于 Model Context Protocol 构建的 MySQL 数据库操作服务器，提供完整的数据库操作功能。

## ✨ 功能特性

- ✅ 连接 MySQL 数据库
- ✅ 列出所有数据库
- ✅ 列出数据库中的所有表
- ✅ 查看表结构（包括列信息、创建语句）
- ✅ 创建表
- ✅ 查询数据（SELECT，支持 WHERE、ORDER BY、LIMIT）
- ✅ 插入数据（INSERT）
- ✅ 更新数据（UPDATE）
- ✅ 删除数据（DELETE）
- ✅ 执行自定义 SQL 语句
- ✅ 从环境变量读取配置

## 🚀 快速开始

### 1. 安装依赖

```bash
cd mysqlMCP
uv sync
```

或者使用 pip：

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件或设置环境变量：

```bash
# MySQL 数据库配置
export MYSQL_HOST=localhost
export MYSQL_PORT=3306
export MYSQL_USER=root
export MYSQL_PASSWORD=your-password
export MYSQL_DATABASE=your_database
export MYSQL_CHARSET=utf8mb4
export MYSQL_COLLATION=utf8mb4_unicode_ci
```

### 3. 在 Cursor 中配置 MCP 服务器

在 Cursor 的设置中添加 MCP 服务器配置：

```json
{
  "mcpServers": {
    "mysql": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/wangyichao/study/mcp/mysqlMCP",
        "run",
        "main.py"
      ],
      "env": {
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USER": "root",
        "MYSQL_PASSWORD": "your-password",
        "MYSQL_DATABASE": "your_database"
      }
    }
  }
}
```

## 📋 可用工具

### 1. `connect_db` - 连接数据库

测试数据库连接是否正常。

**参数：**
- `host` (str): 数据库主机地址
- `port` (int): 数据库端口（默认 3306）
- `user` (str): 数据库用户名
- `password` (str): 数据库密码
- `database` (str): 数据库名称
- `charset` (str, 可选): 字符集（默认 utf8mb4）

**示例：**
```python
connect_db(
    host="localhost",
    port=3306,
    user="root",
    password="password",
    database="test_db"
)
```

### 2. `list_databases` - 列出所有数据库

列出 MySQL 服务器中的所有用户数据库（排除系统数据库）。

**返回：** JSON 格式的数据库列表

**示例：**
```python
list_databases()
```

### 3. `list_tables` - 列出数据库中的所有表

列出指定数据库中的所有表。

**参数：**
- `database` (str, 可选): 数据库名称（如果不提供则使用配置中的数据库）

**返回：** JSON 格式的表列表

**示例：**
```python
list_tables(database="test_db")
```

### 4. `describe_table` - 查看表结构

查看表的详细结构信息，包括列定义和创建语句。

**参数：**
- `table_name` (str): 表名
- `database` (str, 可选): 数据库名称（可选）

**返回：** JSON 格式的表结构信息

**示例：**
```python
describe_table(table_name="users", database="test_db")
```

### 5. `create_table` - 创建表

创建新表。

**参数：**
- `table_name` (str): 表名
- `columns` (str): 列定义（SQL 格式）
- `database` (str, 可选): 数据库名称（可选）
- `engine` (str, 可选): 存储引擎（默认 InnoDB）
- `charset` (str, 可选): 字符集（默认 utf8mb4）
- `collation` (str, 可选): 排序规则（默认 utf8mb4_unicode_ci）

**示例：**
```python
create_table(
    table_name="users",
    columns="id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, email VARCHAR(100) UNIQUE, age INT",
    database="test_db"
)
```

### 6. `select_data` - 查询数据

查询表中的数据，支持 WHERE、ORDER BY、LIMIT 等条件。

**参数：**
- `table_name` (str): 表名
- `columns` (str, 可选): 要查询的列（默认 "*"）
- `where` (str, 可选): WHERE 条件（如 "age > 18"）
- `order_by` (str, 可选): 排序条件（如 "id DESC"）
- `limit` (int, 可选): 限制返回行数
- `offset` (int, 可选): 偏移量
- `database` (str, 可选): 数据库名称（可选）

**返回：** JSON 格式的查询结果

**示例：**
```python
# 查询所有数据
select_data(table_name="users")

# 带条件查询
select_data(
    table_name="users",
    columns="id, name, email",
    where="age > 18",
    order_by="id DESC",
    limit=10
)
```

### 7. `insert_data` - 插入数据

向表中插入数据，支持单条或多条记录。

**参数：**
- `table_name` (str): 表名
- `data` (str): 要插入的数据（JSON 格式）
- `database` (str, 可选): 数据库名称（可选）

**返回：** 插入结果信息

**示例：**
```python
# 插入单条记录
insert_data(
    table_name="users",
    data='{"name": "张三", "email": "zhangsan@example.com", "age": 25}'
)

# 插入多条记录
insert_data(
    table_name="users",
    data='[{"name": "张三", "age": 25}, {"name": "李四", "age": 30}]'
)
```

### 8. `update_data` - 更新数据

更新表中的数据。

**参数：**
- `table_name` (str): 表名
- `set_clause` (str): SET 子句（如 "name = '李四', age = 30"）
- `where` (str): WHERE 条件（如 "id = 1"）
- `database` (str, 可选): 数据库名称（可选）

**返回：** 更新结果信息

**示例：**
```python
update_data(
    table_name="users",
    set_clause="name = '李四', age = 30",
    where="id = 1"
)
```

### 9. `delete_data` - 删除数据

删除表中的数据。

**参数：**
- `table_name` (str): 表名
- `where` (str): WHERE 条件（如 "id = 1" 或 "age < 18"）
- `database` (str, 可选): 数据库名称（可选）

**返回：** 删除结果信息

**示例：**
```python
delete_data(
    table_name="users",
    where="id = 1"
)

# 删除多条记录
delete_data(
    table_name="users",
    where="age < 18"
)
```

### 10. `execute_sql` - 执行自定义 SQL 语句

执行自定义的 SQL 语句（用于复杂查询或特殊操作）。

**参数：**
- `sql` (str): SQL 语句
- `database` (str, 可选): 数据库名称（可选）
- `fetch` (bool, 可选): 是否获取结果（对于 SELECT 查询应设为 true，对于 INSERT/UPDATE/DELETE 应设为 false）

**返回：** JSON 格式的执行结果

**示例：**
```python
# SELECT 查询
execute_sql(
    sql="SELECT COUNT(*) as total FROM users WHERE age > 18",
    fetch=True
)

# UPDATE 操作
execute_sql(
    sql="UPDATE users SET age = age + 1 WHERE id < 10",
    fetch=False
)
```

## 📝 使用示例

### 完整工作流程示例

```python
# 1. 连接数据库
connect_db(host="localhost", port=3306, user="root", password="password", database="test_db")

# 2. 列出所有表
list_tables(database="test_db")

# 3. 创建表
create_table(
    table_name="users",
    columns="id INT PRIMARY KEY AUTO_INCREMENT, name VARCHAR(100) NOT NULL, email VARCHAR(100) UNIQUE, age INT",
    database="test_db"
)

# 4. 查看表结构
describe_table(table_name="users", database="test_db")

# 5. 插入数据
insert_data(
    table_name="users",
    data='{"name": "张三", "email": "zhangsan@example.com", "age": 25}',
    database="test_db"
)

# 6. 查询数据
select_data(
    table_name="users",
    where="age > 20",
    order_by="id DESC",
    database="test_db"
)

# 7. 更新数据
update_data(
    table_name="users",
    set_clause="age = 26",
    where="name = '张三'",
    database="test_db"
)

# 8. 删除数据
delete_data(
    table_name="users",
    where="id = 1",
    database="test_db"
)
```

## 🔧 本地测试

直接运行服务器进行测试：

```bash
uv run main.py
```

## ⚠️ 注意事项

1. **安全性**：
   - 不要在代码中硬编码数据库密码
   - 使用环境变量或安全的配置管理方式
   - 生产环境建议使用连接池和更安全的认证方式

2. **权限**：
   - 确保数据库用户有足够的权限执行所需操作
   - 对于生产环境，建议使用最小权限原则

3. **SQL 注入防护**：
   - 工具内部使用参数化查询来防止 SQL 注入
   - 但在使用 `execute_sql` 执行自定义 SQL 时，请确保 SQL 语句的安全性

4. **字符集**：
   - 默认使用 `utf8mb4` 字符集，支持完整的 Unicode 字符（包括 emoji）
   - 如果数据库使用其他字符集，请在配置中指定

5. **连接管理**：
   - 每次操作都会创建新连接，操作完成后自动关闭
   - 对于高频操作，建议使用连接池（可在代码中扩展）

## 🐛 故障排除

### 连接失败

- 检查 MySQL 服务是否正在运行
- 确认主机地址、端口、用户名和密码是否正确
- 检查防火墙设置
- 确认数据库用户是否有远程连接权限（如果使用远程数据库）

### 权限错误

- 确认数据库用户有足够的权限执行所需操作
- 检查数据库用户是否有访问指定数据库的权限

### 字符编码问题

- 确认数据库和表的字符集设置
- 使用 `utf8mb4` 字符集以支持完整的 Unicode 字符

### 表不存在错误

- 使用 `list_tables` 确认表是否存在
- 检查数据库名称是否正确

## 📚 相关文件

- `main.py`: MCP 服务器主文件
- `pyproject.toml`: 项目配置文件
- `env.example`: 环境变量配置示例

## 📄 许可证

MIT License

