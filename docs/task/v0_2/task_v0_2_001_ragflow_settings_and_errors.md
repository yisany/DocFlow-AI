# Task 001：RAGFlow 配置、错误类型和客户端协议

## 1. 文档信息

- 版本：v0.2
- Task 编号：001
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_001_ragflow_client.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 预期 status：`docs/status/v0_2/status_task_v0_2_001_ragflow_settings_and_errors.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动；
2. 切换到 `dev` 分支并拉取最新代码；
3. 创建或切换到 feature 分支：`feature/v0.2_ragflow_client`；
4. 在该 feature 分支上完成本 task；
5. 完成后停留在该 feature 分支；
6. 不自动合并回 `dev`；
7. 不自动删除分支。

## 3. 任务目标

在 `packages/ragflow_client` 中定义完整的错误类型体系、扩展配置类支持超时控制，并定义客户端与传输层的协议接口，为后续 HTTP 客户端实现奠定基础。

## 4. 背景说明

当前 `packages/ragflow_client` 只有一个简单的 `RagflowSettings` 配置类（14 行代码），缺少：

- 错误类型定义（鉴权失败、超时、网络异常等）
- 超时配置支持
- 客户端协议定义
- 可替换的传输层接口（用于测试注入 Mock）

本 task 是 Feature 001 的第一步，聚焦于**类型定义和协议设计**，不涉及具体 HTTP 请求实现。

## 5. 修改范围

允许修改的文件或模块：

- `packages/ragflow_client/src/ragflow_client/config.py` - 扩展配置类
- `packages/ragflow_client/src/ragflow_client/errors.py` - 新增错误类型
- `packages/ragflow_client/src/ragflow_client/protocol.py` - 新增协议定义
- `packages/ragflow_client/src/ragflow_client/__init__.py` - 更新导出
- `tests/test_ragflow_client_config.py` - 新增配置测试
- `tests/test_ragflow_client_errors.py` - 新增错误类型测试
- `.env.example` - 补充超时配置示例（可选）

## 6. 不允许修改范围

除非用户明确确认，否则不得：

- 实现具体的 HTTP 客户端逻辑（属于 Task 002）
- 定义请求/响应 DTO 模型（属于 Task 002）
- 实现 Mock Transport 或客户端测试（属于 Task 003）
- 修改其他 package 或 apps 中的代码
- 访问真实 RAGFlow 网络服务

## 7. 实施步骤

### 7.1 定义错误类型体系

创建 `packages/ragflow_client/src/ragflow_client/errors.py`：

```python
"""RAGFlow 客户端错误类型定义"""


class RagflowClientError(Exception):
    """RAGFlow 客户端基础错误，所有 RAGFlow 错误的父类"""
    pass


class RagflowConfigError(RagflowClientError):
    """配置缺失或无效（base_url 为空、API key 未提供）"""
    pass


class RagflowAuthError(RagflowClientError):
    """认证失败（401/403 鉴权错误）"""
    pass


class RagflowRequestError(RagflowClientError):
    """客户端请求错误（400 参数错误、资源不存在等）"""
    pass


class RagflowServerError(RagflowClientError):
    """远端服务器错误（5xx 错误）"""
    pass


class RagflowNetworkError(RagflowClientError):
    """网络错误（连接失败、DNS 解析失败）"""
    pass


class RagflowTimeoutError(RagflowClientError):
    """请求超时"""
    pass


class RagflowResponseError(RagflowClientError):
    """响应解析错误（响应格式无效、JSON 解析失败）"""
    pass
```

**设计原则：**
- 参考 `packages/storage/src/docflow_storage/models.py` 的简洁继承模式
- 所有错误继承自 `RagflowClientError`
- 错误类型覆盖配置、鉴权、请求、服务端、网络、超时和响应解析
- 每个错误类包含清晰的 docstring 说明触发场景

### 7.2 扩展配置类

修改 `packages/ragflow_client/src/ragflow_client/config.py`：

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class RagflowSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="RAGFLOW_", extra="ignore")

    base_url: str = ""
    api_key: str = ""
    timeout: float = 30.0          # 新增：默认请求超时（秒）
    upload_timeout: float = 60.0   # 新增：文件上传超时（秒）

    @property
    def configured(self) -> bool:
        """检查 RAGFlow 是否已完整配置（base_url 和 api_key 非空）"""
        return bool(self.base_url and self.api_key)
```

**变更说明：**
- 新增 `timeout` 字段，默认 30 秒（通用请求超时）
- 新增 `upload_timeout` 字段，默认 60 秒（文件上传超时更长）
- 保持现有 `configured` 属性不变
- 环境变量：`RAGFLOW_TIMEOUT`、`RAGFLOW_UPLOAD_TIMEOUT`

### 7.3 定义客户端和传输层协议

创建 `packages/ragflow_client/src/ragflow_client/protocol.py`：

```python
"""RAGFlow 客户端和传输层协议定义"""

from typing import Any, Protocol


class HttpTransport(Protocol):
    """
    可替换的 HTTP 传输层接口。
    
    用于支持测试时注入 Mock Transport，避免真实网络依赖。
    """
    
    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float = 30.0,
    ) -> tuple[int, dict[str, Any]]:
        """
        发送 HTTP 请求并返回响应。
        
        Args:
            method: HTTP 方法（GET, POST, PUT, DELETE 等）
            url: 请求 URL（相对路径或绝对路径）
            headers: 请求头字典（可选）
            json: JSON 请求体（可选）
            files: 文件上传字典（可选）
            timeout: 请求超时时间（秒）
        
        Returns:
            (status_code, response_body) 元组
            - status_code: HTTP 状态码
            - response_body: 响应体（已解析为 dict）
        
        Raises:
            RagflowNetworkError: 网络连接失败
            RagflowTimeoutError: 请求超时
            RagflowResponseError: 响应解析失败
        """
        ...
    
    def close(self) -> None:
        """关闭传输层资源（HTTP 客户端、连接池等）"""
        ...


class RagflowClient(Protocol):
    """
    RAGFlow 客户端协议，定义最小方法集。
    
    基于 RAGFlow HTTP API Reference 设计：
    https://ragflow.io/docs/http_api_reference
    """
    
    # 数据集（知识库）管理
    def create_dataset(self, name: str, **kwargs: Any) -> Any:
        """创建数据集（知识库）"""
        ...
    
    def list_datasets(self, page: int = 1, page_size: int = 30) -> Any:
        """列出数据集"""
        ...
    
    def get_dataset(self, dataset_id: str) -> Any:
        """获取单个数据集详情"""
        ...
    
    def delete_dataset(self, dataset_id: str) -> None:
        """删除数据集"""
        ...
    
    # 文档管理
    def upload_document(self, dataset_id: str, file_path: Any, **kwargs: Any) -> Any:
        """上传文档到指定数据集"""
        ...
    
    def get_document(self, document_id: str) -> Any:
        """获取单个文档详情"""
        ...
    
    def list_documents(self, dataset_id: str, **kwargs: Any) -> Any:
        """列出数据集中的文档"""
        ...
    
    def delete_document(self, document_id: str) -> None:
        """删除文档"""
        ...
    
    # 解析控制
    def start_parsing(self, dataset_id: str) -> None:
        """启动数据集解析任务"""
        ...
    
    def stop_parsing(self, dataset_id: str) -> None:
        """停止数据集解析任务"""
        ...
    
    # 生命周期管理
    def close(self) -> None:
        """关闭客户端资源"""
        ...
```

**设计说明：**
- `HttpTransport`：定义传输层接口，返回 `(status_code, response_body)` 元组
- `RagflowClient`：定义客户端方法签名，返回类型标注为 `Any`（具体类型将在 Task 002 中定义 DTO）
- 方法清单基于 [RAGFlow HTTP API Reference](https://ragflow.io/docs/http_api_reference)
- 首版覆盖数据集、文档和解析控制的核心方法

### 7.4 更新公共接口导出

修改 `packages/ragflow_client/src/ragflow_client/__init__.py`：

```python
from ragflow_client.config import RagflowSettings
from ragflow_client.errors import (
    RagflowAuthError,
    RagflowClientError,
    RagflowConfigError,
    RagflowNetworkError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
    RagflowTimeoutError,
)

__all__ = [
    "RagflowSettings",
    "RagflowClientError",
    "RagflowConfigError",
    "RagflowAuthError",
    "RagflowRequestError",
    "RagflowServerError",
    "RagflowNetworkError",
    "RagflowTimeoutError",
    "RagflowResponseError",
]
```

**说明：**
- 按字母顺序导出错误类型
- 暂不导出 `protocol.py`（协议用于类型检查，不需要运行时导入）
- 客户端实现类将在 Task 002 中导出

### 7.5 编写配置测试

创建 `tests/test_ragflow_client_config.py`：

```python
"""RAGFlow 配置类测试"""

import pytest
from ragflow_client import RagflowSettings


def test_default_settings():
    """测试默认配置"""
    settings = RagflowSettings()
    assert settings.base_url == ""
    assert settings.api_key == ""
    assert settings.timeout == 30.0
    assert settings.upload_timeout == 60.0


def test_configured_property_false_when_empty():
    """测试空配置时 configured 属性为 False"""
    settings = RagflowSettings()
    assert not settings.configured


def test_configured_property_false_when_partial():
    """测试部分配置时 configured 属性为 False"""
    settings = RagflowSettings(base_url="http://localhost")
    assert not settings.configured
    
    settings = RagflowSettings(api_key="test_key")
    assert not settings.configured


def test_configured_property_true_when_complete():
    """测试完整配置时 configured 属性为 True"""
    settings = RagflowSettings(
        base_url="http://localhost:9380",
        api_key="test_key_12345"
    )
    assert settings.configured


def test_custom_timeout():
    """测试自定义超时配置"""
    settings = RagflowSettings(
        base_url="http://localhost",
        api_key="key",
        timeout=60.0,
        upload_timeout=120.0
    )
    assert settings.timeout == 60.0
    assert settings.upload_timeout == 120.0


def test_env_prefix(monkeypatch):
    """测试环境变量加载（使用 RAGFLOW_ 前缀）"""
    monkeypatch.setenv("RAGFLOW_BASE_URL", "http://env-test:9380")
    monkeypatch.setenv("RAGFLOW_API_KEY", "env_key_67890")
    monkeypatch.setenv("RAGFLOW_TIMEOUT", "45.0")
    
    settings = RagflowSettings()
    assert settings.base_url == "http://env-test:9380"
    assert settings.api_key == "env_key_67890"
    assert settings.timeout == 45.0
    assert settings.configured
```

### 7.6 编写错误类型测试

创建 `tests/test_ragflow_client_errors.py`：

```python
"""RAGFlow 错误类型测试"""

import pytest
from ragflow_client import (
    RagflowAuthError,
    RagflowClientError,
    RagflowConfigError,
    RagflowNetworkError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
    RagflowTimeoutError,
)


def test_all_errors_inherit_from_base():
    """测试所有错误类都继承自 RagflowClientError"""
    error_classes = [
        RagflowConfigError,
        RagflowAuthError,
        RagflowRequestError,
        RagflowServerError,
        RagflowNetworkError,
        RagflowTimeoutError,
        RagflowResponseError,
    ]
    
    for error_class in error_classes:
        assert issubclass(error_class, RagflowClientError)


def test_base_error_is_exception():
    """测试基础错误类继承自 Exception"""
    assert issubclass(RagflowClientError, Exception)


def test_raise_config_error():
    """测试抛出配置错误"""
    with pytest.raises(RagflowConfigError, match="missing config"):
        raise RagflowConfigError("missing config")


def test_raise_auth_error():
    """测试抛出认证错误"""
    with pytest.raises(RagflowAuthError, match="unauthorized"):
        raise RagflowAuthError("unauthorized")


def test_raise_request_error():
    """测试抛出请求错误"""
    with pytest.raises(RagflowRequestError, match="invalid request"):
        raise RagflowRequestError("invalid request")


def test_raise_server_error():
    """测试抛出服务器错误"""
    with pytest.raises(RagflowServerError, match="500 error"):
        raise RagflowServerError("500 error")


def test_raise_network_error():
    """测试抛出网络错误"""
    with pytest.raises(RagflowNetworkError, match="connection failed"):
        raise RagflowNetworkError("connection failed")


def test_raise_timeout_error():
    """测试抛出超时错误"""
    with pytest.raises(RagflowTimeoutError, match="timeout"):
        raise RagflowTimeoutError("timeout")


def test_raise_response_error():
    """测试抛出响应解析错误"""
    with pytest.raises(RagflowResponseError, match="invalid json"):
        raise RagflowResponseError("invalid json")


def test_catch_with_base_error():
    """测试可以用基础错误类捕获所有子类错误"""
    with pytest.raises(RagflowClientError):
        raise RagflowAuthError("test")
    
    with pytest.raises(RagflowClientError):
        raise RagflowTimeoutError("test")
```

### 7.7 更新环境变量示例（可选）

如果需要，可在 `.env.example` 中补充超时配置示例：

```bash
# RAGFlow credentials must only be configured in local environment variables.
RAGFLOW_BASE_URL=
RAGFLOW_API_KEY=
RAGFLOW_TIMEOUT=30.0
RAGFLOW_UPLOAD_TIMEOUT=60.0
```

**说明：** 由于当前 `.env.example` 已有 `RAGFLOW_BASE_URL` 和 `RAGFLOW_API_KEY`，超时配置为可选补充。如果不补充，配置类会使用默认值。

## 8. 验收标准

- [x] `errors.py` 定义了 8 个错误类（1 个基础类 + 7 个子类）
- [x] 所有错误类都继承自 `RagflowClientError`
- [x] `RagflowSettings` 增加了 `timeout` 和 `upload_timeout` 字段
- [x] `protocol.py` 定义了 `HttpTransport` 和 `RagflowClient` 协议
- [x] `__init__.py` 正确导出所有错误类和配置类
- [x] `test_ragflow_client_config.py` 覆盖配置验证、环境变量加载
- [x] `test_ragflow_client_errors.py` 覆盖错误类继承关系和抛出行为
- [x] 所有测试通过
- [x] `ruff check` 无错误

## 9. 测试要求

必须运行：

```powershell
# 运行新增的测试
python -m pytest tests/test_ragflow_client_config.py -v
python -m pytest tests/test_ragflow_client_errors.py -v

# 运行完整测试套件
python -m pytest

# 代码检查
python -m ruff check packages/ragflow_client
```

所有命令必须通过，不得跳过失败测试。

## 10. 交付物

- 代码：
  - `packages/ragflow_client/src/ragflow_client/errors.py` (新增)
  - `packages/ragflow_client/src/ragflow_client/protocol.py` (新增)
  - `packages/ragflow_client/src/ragflow_client/config.py` (修改)
  - `packages/ragflow_client/src/ragflow_client/__init__.py` (修改)

- 测试：
  - `tests/test_ragflow_client_config.py` (新增)
  - `tests/test_ragflow_client_errors.py` (新增)

- 文档：
  - `.env.example` (可选修改)
  - `docs/status/v0_2/status_task_v0_2_001_ragflow_settings_and_errors.md` (生成)

## 11. 注意事项

- 本 task 只定义类型和协议，**不实现具体 HTTP 请求逻辑**
- 不访问真实 RAGFlow 网络服务
- 不定义请求/响应 DTO 模型（属于 Task 002）
- 不实现 Mock Transport 或客户端测试（属于 Task 003）
- 错误消息不应包含敏感信息（API key、内部服务细节）
- 所有新增文件使用 UTF-8 编码
- 遵循项目 Ruff 配置：行宽 100，规则集 `E`、`F`、`I`、`UP`
