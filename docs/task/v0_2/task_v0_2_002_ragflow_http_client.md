# Task 002：RAGFlow HTTP 客户端实现

## 1. 文档信息

- 版本：v0.2
- Task 编号：002
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_001_ragflow_client.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 001（配置、错误类型和协议定义）
- 预期 status：`docs/status/v0_2/status_task_v0_2_002_ragflow_http_client.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动；
2. 确认已在 `feature/v0.2_ragflow_client` 分支（Task 001 已完成）；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不自动删除分支。

## 3. 任务目标

实现 RAGFlow HTTP 客户端的核心功能，包括：
- 基于 httpx 的传输层实现（鉴权、超时、错误转换）
- 请求/响应 DTO 模型定义
- 客户端主类实现（数据集、文档、解析方法）
- 更新公共接口导出

## 4. 背景说明

Task 001 已完成错误类型、配置扩展和协议定义，本 task 在此基础上实现具体的 HTTP 客户端逻辑。

**关键依赖：**
- `RagflowSettings`（配置类，含超时字段）
- `RagflowClientError` 及子类（错误类型）
- `HttpTransport` 和 `RagflowClient` 协议

**实现目标：**
- 封装 httpx 进行 HTTP 请求
- 自动添加 `Authorization: Bearer {api_key}` 头
- 将 HTTP 状态码和 RAGFlow 响应转换为 DocFlow 错误类型
- 定义数据集、文档的请求/响应 DTO
- 上层模块无需感知 RAGFlow 原始字段或 HTTP 细节

## 5. 修改范围

允许修改的文件或模块：

- `packages/ragflow_client/src/ragflow_client/models.py` - 新增请求/响应 DTO
- `packages/ragflow_client/src/ragflow_client/transport.py` - 新增 httpx 传输层实现
- `packages/ragflow_client/src/ragflow_client/client.py` - 新增客户端主实现
- `packages/ragflow_client/src/ragflow_client/__init__.py` - 更新导出
- `tests/test_ragflow_client_transport.py` - 新增传输层测试（可选，Task 003 重点）

## 6. 不允许修改范围

除非用户明确确认，否则不得：

- 修改 Task 001 已完成的 `config.py`、`errors.py`、`protocol.py`
- 实现完整的客户端测试（属于 Task 003）
- 实现业务层的文档入库流程（属于 Feature 003）
- 新增数据库模型或外部 ID 映射（属于 Feature 002）
- 访问真实 RAGFlow 网络服务（测试在 Task 003 中使用 Mock）
- 修改其他 package 或 apps 中的代码

## 7. 实施步骤

### 7.1 定义请求/响应 DTO 模型

创建 `packages/ragflow_client/src/ragflow_client/models.py`：

```python
"""RAGFlow 请求/响应数据模型"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DatasetResponse:
    """数据集（知识库）响应"""
    id: str
    name: str
    chunk_method: str
    embedding_model: str
    created_at: str


@dataclass(frozen=True)
class DatasetListResponse:
    """数据集列表响应"""
    datasets: tuple[DatasetResponse, ...]
    total: int


@dataclass(frozen=True)
class DocumentResponse:
    """文档响应"""
    id: str
    name: str
    size: int
    status: str  # "GREEN", "YELLOW", "RED"
    chunk_count: int
    progress: float
    created_at: str


@dataclass(frozen=True)
class DocumentListResponse:
    """文档列表响应"""
    documents: tuple[DocumentResponse, ...]
    total: int
```

**设计说明：**
- 使用 `dataclass(frozen=True)` 保持不可变性（参考 `document_parser/models.py`）
- 将 RAGFlow 原始字段（如 `kb_id`）映射为 DocFlow 命名（`dataset_id`）
- 时间戳保持字符串格式（首版不转换为 datetime）
- 使用 `tuple` 而非 `list` 保持不可变性
- 状态字段保持字符串（不定义枚举，避免过度耦合 RAGFlow）

### 7.2 实现 httpx 传输层

创建 `packages/ragflow_client/src/ragflow_client/transport.py`：

```python
"""基于 httpx 的 HTTP 传输层实现"""

from typing import Any

import httpx

from ragflow_client.errors import (
    RagflowNetworkError,
    RagflowResponseError,
    RagflowTimeoutError,
)


class HttpxTransport:
    """
    基于 httpx 的传输层实现。
    
    自动添加鉴权 Header，统一超时控制，将 httpx 异常转换为 RAGFlow 错误类型。
    """
    
    def __init__(self, base_url: str, api_key: str, timeout: float = 30.0):
        """
        初始化 httpx 传输层。
        
        Args:
            base_url: RAGFlow 服务基础 URL（如 http://localhost:9380）
            api_key: RAGFlow API Key
            timeout: 默认请求超时（秒）
        """
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.default_timeout = timeout
        
        self.client = httpx.Client(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=self.default_timeout,
        )
    
    def request(
        self,
        method: str,
        url: str,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        timeout: float | None = None,
    ) -> tuple[int, dict[str, Any]]:
        """
        发送 HTTP 请求并返回响应。
        
        Args:
            method: HTTP 方法（GET, POST, PUT, DELETE 等）
            url: 请求 URL（相对路径，如 /api/v1/datasets）
            headers: 额外请求头（可选，会合并到默认 Authorization 头）
            json: JSON 请求体（可选）
            files: 文件上传字典（可选）
            timeout: 请求超时时间（秒，覆盖默认超时）
        
        Returns:
            (status_code, response_body) 元组
        
        Raises:
            RagflowTimeoutError: 请求超时
            RagflowNetworkError: 网络连接失败
            RagflowResponseError: 响应解析失败
        """
        try:
            response = self.client.request(
                method=method,
                url=url,
                headers=headers,
                json=json,
                files=files,
                timeout=timeout if timeout is not None else self.default_timeout,
            )
            
            # 尝试解析 JSON 响应
            try:
                body = response.json()
            except Exception:
                # 如果响应不是 JSON，返回空字典
                body = {}
            
            return response.status_code, body
        
        except httpx.TimeoutException as e:
            raise RagflowTimeoutError(f"Request timeout: {e}") from e
        except httpx.NetworkError as e:
            raise RagflowNetworkError(f"Network error: {e}") from e
        except Exception as e:
            raise RagflowResponseError(f"Unexpected error: {e}") from e
    
    def close(self) -> None:
        """关闭 httpx 客户端和连接池"""
        self.client.close()
```

**关键实现：**
- 初始化时自动设置 `Authorization: Bearer {api_key}` 头
- 支持覆盖单次请求的超时时间（如文件上传使用更长超时）
- 将 `httpx.TimeoutException` → `RagflowTimeoutError`
- 将 `httpx.NetworkError` → `RagflowNetworkError`
- 响应非 JSON 时返回空字典（避免解析异常）

### 7.3 实现客户端主类

创建 `packages/ragflow_client/src/ragflow_client/client.py`：

```python
"""RAGFlow HTTP 客户端实现"""

from pathlib import Path
from typing import Any

from ragflow_client.config import RagflowSettings
from ragflow_client.errors import (
    RagflowAuthError,
    RagflowConfigError,
    RagflowRequestError,
    RagflowResponseError,
    RagflowServerError,
)
from ragflow_client.models import (
    DatasetListResponse,
    DatasetResponse,
    DocumentListResponse,
    DocumentResponse,
)
from ragflow_client.protocol import HttpTransport
from ragflow_client.transport import HttpxTransport


class HttpxRagflowClient:
    """
    基于 httpx 的 RAGFlow 客户端实现。
    
    封装 RAGFlow HTTP API，提供数据集、文档、解析控制方法。
    支持注入 Mock Transport 用于测试。
    """
    
    def __init__(
        self,
        settings: RagflowSettings,
        transport: HttpTransport | None = None,
    ):
        """
        初始化 RAGFlow 客户端。
        
        Args:
            settings: RAGFlow 配置（base_url, api_key, timeout）
            transport: 可选的传输层实现（用于测试注入 Mock）
        
        Raises:
            RagflowConfigError: 配置不完整（base_url 或 api_key 为空）
        """
        if not settings.configured:
            raise RagflowConfigError(
                "RAGFlow not configured: base_url and api_key are required"
            )
        
        self.settings = settings
        self.transport = transport or HttpxTransport(
            base_url=settings.base_url,
            api_key=settings.api_key,
            timeout=settings.timeout,
        )
    
    # ========== 数据集管理 ==========
    
    def create_dataset(
        self,
        name: str,
        chunk_method: str = "naive",
        embedding_model: str = "BAAI/bge-large-zh-v1.5",
        **kwargs: Any,
    ) -> DatasetResponse:
        """
        创建数据集（知识库）。
        
        Args:
            name: 数据集名称
            chunk_method: 切片方法（默认 "naive"）
            embedding_model: 嵌入模型（默认 "BAAI/bge-large-zh-v1.5"）
            **kwargs: 其他可选参数
        
        Returns:
            DatasetResponse: 创建的数据集信息
        
        Raises:
            RagflowAuthError: 鉴权失败
            RagflowRequestError: 请求参数错误
            RagflowServerError: 服务器错误
        """
        payload = {
            "name": name,
            "chunk_method": chunk_method,
            "embedding_model": embedding_model,
            **kwargs,
        }
        
        status, body = self.transport.request("POST", "/api/v1/datasets", json=payload)
        data = self._handle_response(status, body)
        
        return DatasetResponse(
            id=data.get("id", ""),
            name=data.get("name", ""),
            chunk_method=data.get("chunk_method", ""),
            embedding_model=data.get("embedding_model", ""),
            created_at=data.get("created_at", ""),
        )
    
    def list_datasets(
        self,
        page: int = 1,
        page_size: int = 30,
    ) -> DatasetListResponse:
        """
        列出数据集。
        
        Args:
            page: 页码（从 1 开始）
            page_size: 每页数量
        
        Returns:
            DatasetListResponse: 数据集列表和总数
        """
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets?page={page}&page_size={page_size}",
        )
        data = self._handle_response(status, body)
        
        datasets = tuple(
            DatasetResponse(
                id=item.get("id", ""),
                name=item.get("name", ""),
                chunk_method=item.get("chunk_method", ""),
                embedding_model=item.get("embedding_model", ""),
                created_at=item.get("created_at", ""),
            )
            for item in data.get("datasets", [])
        )
        
        return DatasetListResponse(
            datasets=datasets,
            total=data.get("total", 0),
        )
    
    def get_dataset(self, dataset_id: str) -> DatasetResponse:
        """
        获取单个数据集详情。
        
        Args:
            dataset_id: 数据集 ID
        
        Returns:
            DatasetResponse: 数据集信息
        """
        status, body = self.transport.request("GET", f"/api/v1/datasets/{dataset_id}")
        data = self._handle_response(status, body)
        
        return DatasetResponse(
            id=data.get("id", ""),
            name=data.get("name", ""),
            chunk_method=data.get("chunk_method", ""),
            embedding_model=data.get("embedding_model", ""),
            created_at=data.get("created_at", ""),
        )
    
    def delete_dataset(self, dataset_id: str) -> None:
        """
        删除数据集。
        
        Args:
            dataset_id: 数据集 ID
        """
        status, body = self.transport.request("DELETE", f"/api/v1/datasets/{dataset_id}")
        self._handle_response(status, body)
    
    # ========== 文档管理 ==========
    
    def upload_document(
        self,
        dataset_id: str,
        file_path: Path,
        parser_method: str = "naive",
        **kwargs: Any,
    ) -> DocumentResponse:
        """
        上传文档到指定数据集。
        
        Args:
            dataset_id: 数据集 ID
            file_path: 文档文件路径
            parser_method: 解析方法（默认 "naive"）
            **kwargs: 其他可选参数
        
        Returns:
            DocumentResponse: 上传的文档信息
        """
        with file_path.open("rb") as f:
            files = {
                "file": (file_path.name, f, "application/octet-stream"),
            }
            
            # 文件上传使用更长超时
            status, body = self.transport.request(
                "POST",
                f"/api/v1/datasets/{dataset_id}/documents",
                files=files,
                timeout=self.settings.upload_timeout,
            )
        
        data = self._handle_response(status, body)
        
        return DocumentResponse(
            id=data.get("id", ""),
            name=data.get("name", ""),
            size=data.get("size", 0),
            status=data.get("status", ""),
            chunk_count=data.get("chunk_count", 0),
            progress=data.get("progress", 0.0),
            created_at=data.get("created_at", ""),
        )
    
    def get_document(self, document_id: str) -> DocumentResponse:
        """
        获取单个文档详情。
        
        Args:
            document_id: 文档 ID
        
        Returns:
            DocumentResponse: 文档信息
        """
        status, body = self.transport.request("GET", f"/api/v1/documents/{document_id}")
        data = self._handle_response(status, body)
        
        return DocumentResponse(
            id=data.get("id", ""),
            name=data.get("name", ""),
            size=data.get("size", 0),
            status=data.get("status", ""),
            chunk_count=data.get("chunk_count", 0),
            progress=data.get("progress", 0.0),
            created_at=data.get("created_at", ""),
        )
    
    def list_documents(
        self,
        dataset_id: str,
        page: int = 1,
        page_size: int = 30,
        **kwargs: Any,
    ) -> DocumentListResponse:
        """
        列出数据集中的文档。
        
        Args:
            dataset_id: 数据集 ID
            page: 页码（从 1 开始）
            page_size: 每页数量
            **kwargs: 其他可选参数
        
        Returns:
            DocumentListResponse: 文档列表和总数
        """
        status, body = self.transport.request(
            "GET",
            f"/api/v1/datasets/{dataset_id}/documents?page={page}&page_size={page_size}",
        )
        data = self._handle_response(status, body)
        
        documents = tuple(
            DocumentResponse(
                id=item.get("id", ""),
                name=item.get("name", ""),
                size=item.get("size", 0),
                status=item.get("status", ""),
                chunk_count=item.get("chunk_count", 0),
                progress=item.get("progress", 0.0),
                created_at=item.get("created_at", ""),
            )
            for item in data.get("documents", [])
        )
        
        return DocumentListResponse(
            documents=documents,
            total=data.get("total", 0),
        )
    
    def delete_document(self, document_id: str) -> None:
        """
        删除文档。
        
        Args:
            document_id: 文档 ID
        """
        status, body = self.transport.request("DELETE", f"/api/v1/documents/{document_id}")
        self._handle_response(status, body)
    
    # ========== 解析控制 ==========
    
    def start_parsing(self, dataset_id: str) -> None:
        """
        启动数据集解析任务。
        
        Args:
            dataset_id: 数据集 ID
        """
        status, body = self.transport.request("POST", f"/api/v1/datasets/{dataset_id}/parse")
        self._handle_response(status, body)
    
    def stop_parsing(self, dataset_id: str) -> None:
        """
        停止数据集解析任务。
        
        Args:
            dataset_id: 数据集 ID
        """
        status, body = self.transport.request("DELETE", f"/api/v1/datasets/{dataset_id}/parse")
        self._handle_response(status, body)
    
    # ========== 生命周期管理 ==========
    
    def close(self) -> None:
        """关闭客户端资源（HTTP 客户端、连接池等）"""
        self.transport.close()
    
    # ========== 内部辅助方法 ==========
    
    def _handle_response(self, status: int, body: dict[str, Any]) -> dict[str, Any]:
        """
        统一响应处理和错误转换。
        
        RAGFlow API 响应格式：
        {
            "code": 0,        # 0 表示成功，非 0 表示业务错误
            "message": "...",
            "data": {...}
        }
        
        Args:
            status: HTTP 状态码
            body: 响应体（已解析为 dict）
        
        Returns:
            响应中的 data 字段
        
        Raises:
            RagflowAuthError: 401/403 鉴权失败
            RagflowRequestError: 400 或业务错误码非 0
            RagflowServerError: 5xx 服务器错误
            RagflowResponseError: 其他异常状态
        """
        # 处理 HTTP 状态码错误
        if status == 401:
            raise RagflowAuthError("Authentication failed: invalid API key")
        elif status == 403:
            raise RagflowAuthError("Permission denied: insufficient privileges")
        elif status == 404:
            raise RagflowRequestError("Resource not found")
        elif 400 <= status < 500:
            message = body.get("message", f"Client error: {status}")
            raise RagflowRequestError(message)
        elif 500 <= status < 600:
            message = body.get("message", f"Server error: {status}")
            raise RagflowServerError(message)
        elif not (200 <= status < 300):
            raise RagflowResponseError(f"Unexpected status code: {status}")
        
        # 检查 RAGFlow 业务错误码
        code = body.get("code")
        if code is not None and code != 0:
            message = body.get("message", f"RAGFlow error code: {code}")
            raise RagflowRequestError(message)
        
        # 返回 data 字段（如果不存在则返回空字典）
        return body.get("data", {})
```

**关键实现：**
- 初始化时检查配置完整性（`configured` 属性）
- 支持注入 Mock Transport（用于测试）
- 文件上传使用 `upload_timeout`（更长超时）
- 统一错误转换逻辑（`_handle_response`）
- 所有方法返回强类型 DTO（不暴露原始字典）

### 7.4 更新公共接口导出

修改 `packages/ragflow_client/src/ragflow_client/__init__.py`：

```python
from ragflow_client.client import HttpxRagflowClient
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
from ragflow_client.models import (
    DatasetListResponse,
    DatasetResponse,
    DocumentListResponse,
    DocumentResponse,
)

__all__ = [
    # 客户端
    "HttpxRagflowClient",
    # 配置
    "RagflowSettings",
    # 错误类型
    "RagflowClientError",
    "RagflowConfigError",
    "RagflowAuthError",
    "RagflowRequestError",
    "RagflowServerError",
    "RagflowNetworkError",
    "RagflowTimeoutError",
    "RagflowResponseError",
    # 数据模型
    "DatasetResponse",
    "DatasetListResponse",
    "DocumentResponse",
    "DocumentListResponse",
]
```

**说明：**
- 新增 `HttpxRagflowClient` 导出
- 新增 DTO 模型导出
- 按类别分组（客户端、配置、错误、模型）

## 8. 验收标准

- [x] `models.py` 定义了 4 个 DTO 类（2 个数据集、2 个文档）
- [x] `transport.py` 实现了 `HttpxTransport` 类（鉴权、超时、错误转换）
- [x] `client.py` 实现了 `HttpxRagflowClient` 类
- [x] 客户端实现了 11 个方法（4 个数据集 + 5 个文档 + 2 个解析控制）
- [x] 初始化时检查配置完整性，配置缺失抛出 `RagflowConfigError`
- [x] 文件上传使用 `upload_timeout`
- [x] `_handle_response` 统一错误转换（401 → `RagflowAuthError`，5xx → `RagflowServerError`）
- [x] `__init__.py` 导出客户端、DTO 模型
- [x] 代码通过 `ruff check` 检查

## 9. 测试要求

本 task 主要实现客户端逻辑，**完整的 Mock 测试在 Task 003 中完成**。

但仍需确保：

```powershell
# 代码检查（必须通过）
python -m ruff check packages/ragflow_client

# 运行现有测试（Task 001 的测试仍需通过）
python -m pytest tests/test_ragflow_client_config.py -v
python -m pytest tests/test_ragflow_client_errors.py -v
```

如果有时间，可补充简单的初始化测试：

```python
# tests/test_ragflow_client_init.py（可选）
from ragflow_client import HttpxRagflowClient, RagflowSettings, RagflowConfigError
import pytest

def test_client_init_raises_when_not_configured():
    """测试配置不完整时初始化抛出异常"""
    settings = RagflowSettings()
    with pytest.raises(RagflowConfigError, match="not configured"):
        HttpxRagflowClient(settings)

def test_client_init_success_when_configured():
    """测试配置完整时初始化成功"""
    settings = RagflowSettings(base_url="http://test", api_key="key")
    client = HttpxRagflowClient(settings)
    assert client.settings == settings
    client.close()
```

## 10. 交付物

- 代码：
  - `packages/ragflow_client/src/ragflow_client/models.py` (新增)
  - `packages/ragflow_client/src/ragflow_client/transport.py` (新增)
  - `packages/ragflow_client/src/ragflow_client/client.py` (新增)
  - `packages/ragflow_client/src/ragflow_client/__init__.py` (修改)

- 测试（可选）：
  - `tests/test_ragflow_client_init.py` (可选新增)

- 文档：
  - `docs/status/v0_2/status_task_v0_2_002_ragflow_http_client.md` (生成)

## 11. 注意事项

- 本 task 实现客户端逻辑，**不包含完整的 Mock 测试**（属于 Task 003）
- 不访问真实 RAGFlow 网络服务
- 客户端初始化失败应抛出明确错误（`RagflowConfigError`）
- 错误消息不应包含 API key 或敏感信息
- URL 路径基于 [RAGFlow HTTP API Reference](https://ragflow.io/docs/http_api_reference)
- 如果 RAGFlow API 实际路径与文档不符，需要在 status 中记录差异
- 遵循项目 Ruff 配置：行宽 100，规则集 `E`、`F`、`I`、`UP`
