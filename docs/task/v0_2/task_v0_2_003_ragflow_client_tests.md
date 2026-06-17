# Task 003：RAGFlow 客户端测试

## 1. 文档信息

- 版本：v0.2
- Task 编号：003
- 状态：ready
- 关联 baseline：`docs/baseline/v0_2_baseline.md`
- 关联 feature：`docs/feature/v0_2/feature_v0_2_001_ragflow_client.md`
- 关联 mapping：`docs/mapping/v0_2_mapping.md`
- 前置任务：Task 001、Task 002（配置、错误、协议、客户端实现）
- 预期 status：`docs/status/v0_2/status_task_v0_2_003_ragflow_client_tests.md`

## 2. 分支要求

Agent 执行本任务前，必须：

1. 确认当前仓库无未提交的用户改动；
2. 确认已在 `feature/v0.2_ragflow_client` 分支（Task 001、002 已完成）；
3. 在该 feature 分支上完成本 task；
4. 完成后停留在该 feature 分支；
5. 不自动合并回 `dev`；
6. 不自动删除分支。

## 3. 任务目标

使用假传输层（Mock Transport）覆盖 RAGFlow 客户端的所有核心场景：
- 成功响应解析
- 错误转换（401、403、400、5xx）
- 超时和网络异常
- 无效响应格式
- 配置验证

确保单元测试不依赖真实 RAGFlow 网络服务。

## 4. 背景说明

Task 001 已定义错误类型和协议，Task 002 已实现客户端逻辑，本 task 补充完整的单元测试。

**测试策略：**
- 使用 Mock Transport 注入预设响应，验证客户端逻辑
- 覆盖成功路径和所有错误分支
- 验证请求参数构造正确性
- 验证响应解析和 DTO 转换
- 不依赖真实网络服务

**已有测试（Task 001）：**
- `tests/test_ragflow_client_config.py` - 配置类测试
- `tests/test_ragflow_client_errors.py` - 错误类型测试

**本 task 新增：**
- Mock Transport 实现
- 客户端方法测试（数据集、文档、解析）
- 错误转换测试
- 边界场景测试

## 5. 修改范围

允许修改的文件或模块：

- `tests/test_ragflow_client_mock.py` - 新增客户端 Mock 测试
- `tests/conftest.py` - 新增 Mock Transport fixture（如果需要）
- `tests/test_ragflow_client_config.py` - 补充配置测试（如果需要）

## 6. 不允许修改范围

除非用户明确确认，否则不得：

- 修改 `packages/ragflow_client` 源代码（Task 001、002 已完成）
- 访问真实 RAGFlow 网络服务
- 引入 `requests-mock`、`responses` 等第三方 Mock 库（使用自定义 Mock Transport）
- 修改其他 package 或 apps 中的代码

## 7. 实施步骤

### 7.1 实现 Mock Transport

在 `tests/test_ragflow_client_mock.py` 开头定义 Mock Transport：

```python
"""RAGFlow 客户端 Mock 测试"""

from pathlib import Path
from typing import Any

import pytest

from ragflow_client import (
    HttpxRagflowClient,
    RagflowAuthError,
    RagflowClientError,
    RagflowConfigError,
    RagflowRequestError,
    RagflowServerError,
    RagflowSettings,
)


class MockTransport:
    """
    假传输层，用于测试时注入预设响应。
    
    不依赖真实网络，记录所有请求调用。
    """
    
    def __init__(self, responses: list[tuple[int, dict[str, Any]]]):
        """
        初始化 Mock Transport。
        
        Args:
            responses: 预设响应列表，每个元素为 (status_code, response_body)
        """
        self.responses = responses
        self.calls: list[tuple[str, str]] = []  # 记录 (method, url)
    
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
        返回预设响应，记录请求调用。
        
        Returns:
            (status_code, response_body) 元组
        
        Raises:
            RuntimeError: 响应列表已耗尽
        """
        self.calls.append((method, url))
        
        if not self.responses:
            raise RuntimeError("No mock response available")
        
        return self.responses.pop(0)
    
    def close(self) -> None:
        """关闭资源（Mock 不需要真实关闭）"""
        pass
```

**设计说明：**
- 预设响应列表，按调用顺序返回
- 记录所有请求调用（method, url）用于验证
- 实现 `HttpTransport` 协议
- 不依赖 httpx 或其他网络库

### 7.2 配置和初始化测试

```python
@pytest.fixture
def mock_settings() -> RagflowSettings:
    """测试用配置"""
    return RagflowSettings(
        base_url="http://mock-ragflow:9380",
        api_key="mock_api_key_12345",
        timeout=10.0,
        upload_timeout=30.0,
    )


def test_client_init_raises_when_not_configured():
    """测试配置不完整时初始化抛出 RagflowConfigError"""
    settings = RagflowSettings()  # base_url 和 api_key 为空
    
    with pytest.raises(RagflowConfigError, match="not configured"):
        HttpxRagflowClient(settings)


def test_client_init_success_when_configured(mock_settings):
    """测试配置完整时初始化成功"""
    transport = MockTransport([])
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    assert client.settings == mock_settings
    assert client.transport == transport
    
    client.close()
```

### 7.3 数据集方法测试

```python
def test_create_dataset_success(mock_settings):
    """测试创建数据集成功"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "message": "success",
            "data": {
                "id": "ds_123",
                "name": "test_dataset",
                "chunk_method": "naive",
                "embedding_model": "BAAI/bge-large-zh-v1.5",
                "created_at": "2026-06-17T10:00:00Z",
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.create_dataset(name="test_dataset")
    
    assert result.id == "ds_123"
    assert result.name == "test_dataset"
    assert result.chunk_method == "naive"
    assert transport.calls[0] == ("POST", "/api/v1/datasets")
    
    client.close()


def test_list_datasets_success(mock_settings):
    """测试列出数据集成功"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "datasets": [
                    {
                        "id": "ds_001",
                        "name": "dataset_1",
                        "chunk_method": "naive",
                        "embedding_model": "model_1",
                        "created_at": "2026-01-01T00:00:00Z",
                    },
                    {
                        "id": "ds_002",
                        "name": "dataset_2",
                        "chunk_method": "qa",
                        "embedding_model": "model_2",
                        "created_at": "2026-01-02T00:00:00Z",
                    },
                ],
                "total": 2,
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.list_datasets(page=1, page_size=10)
    
    assert len(result.datasets) == 2
    assert result.total == 2
    assert result.datasets[0].id == "ds_001"
    assert result.datasets[1].name == "dataset_2"
    assert transport.calls[0] == ("GET", "/api/v1/datasets?page=1&page_size=10")
    
    client.close()


def test_get_dataset_success(mock_settings):
    """测试获取单个数据集成功"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "id": "ds_456",
                "name": "my_dataset",
                "chunk_method": "qa",
                "embedding_model": "custom_model",
                "created_at": "2026-06-01T12:00:00Z",
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.get_dataset(dataset_id="ds_456")
    
    assert result.id == "ds_456"
    assert result.name == "my_dataset"
    assert transport.calls[0] == ("GET", "/api/v1/datasets/ds_456")
    
    client.close()


def test_delete_dataset_success(mock_settings):
    """测试删除数据集成功"""
    transport = MockTransport([
        (200, {"code": 0, "message": "deleted"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    client.delete_dataset(dataset_id="ds_789")
    
    assert transport.calls[0] == ("DELETE", "/api/v1/datasets/ds_789")
    
    client.close()
```

### 7.4 文档方法测试

```python
def test_upload_document_success(mock_settings, tmp_path):
    """测试上传文档成功"""
    # 创建临时文件
    test_file = tmp_path / "test.pdf"
    test_file.write_bytes(b"fake pdf content")
    
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "id": "doc_123",
                "name": "test.pdf",
                "size": 1024,
                "status": "GREEN",
                "chunk_count": 10,
                "progress": 1.0,
                "created_at": "2026-06-17T11:00:00Z",
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.upload_document(dataset_id="ds_001", file_path=test_file)
    
    assert result.id == "doc_123"
    assert result.name == "test.pdf"
    assert result.status == "GREEN"
    assert transport.calls[0] == ("POST", "/api/v1/datasets/ds_001/documents")
    
    client.close()


def test_get_document_success(mock_settings):
    """测试获取单个文档成功"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "id": "doc_456",
                "name": "document.docx",
                "size": 2048,
                "status": "YELLOW",
                "chunk_count": 5,
                "progress": 0.5,
                "created_at": "2026-06-15T10:00:00Z",
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.get_document(document_id="doc_456")
    
    assert result.id == "doc_456"
    assert result.status == "YELLOW"
    assert result.progress == 0.5
    assert transport.calls[0] == ("GET", "/api/v1/documents/doc_456")
    
    client.close()


def test_list_documents_success(mock_settings):
    """测试列出文档成功"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "documents": [
                    {
                        "id": "doc_001",
                        "name": "file1.pdf",
                        "size": 1000,
                        "status": "GREEN",
                        "chunk_count": 8,
                        "progress": 1.0,
                        "created_at": "2026-06-01T00:00:00Z",
                    },
                ],
                "total": 1,
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.list_documents(dataset_id="ds_001", page=1, page_size=20)
    
    assert len(result.documents) == 1
    assert result.total == 1
    assert result.documents[0].name == "file1.pdf"
    assert transport.calls[0] == ("GET", "/api/v1/datasets/ds_001/documents?page=1&page_size=20")
    
    client.close()


def test_delete_document_success(mock_settings):
    """测试删除文档成功"""
    transport = MockTransport([
        (200, {"code": 0, "message": "deleted"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    client.delete_document(document_id="doc_789")
    
    assert transport.calls[0] == ("DELETE", "/api/v1/documents/doc_789")
    
    client.close()
```

### 7.5 解析控制测试

```python
def test_start_parsing_success(mock_settings):
    """测试启动解析成功"""
    transport = MockTransport([
        (200, {"code": 0, "message": "parsing started"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    client.start_parsing(dataset_id="ds_001")
    
    assert transport.calls[0] == ("POST", "/api/v1/datasets/ds_001/parse")
    
    client.close()


def test_stop_parsing_success(mock_settings):
    """测试停止解析成功"""
    transport = MockTransport([
        (200, {"code": 0, "message": "parsing stopped"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    client.stop_parsing(dataset_id="ds_001")
    
    assert transport.calls[0] == ("DELETE", "/api/v1/datasets/ds_001/parse")
    
    client.close()
```

### 7.6 错误转换测试

```python
def test_auth_error_on_401(mock_settings):
    """测试 401 响应转换为 RagflowAuthError"""
    transport = MockTransport([
        (401, {"message": "Unauthorized"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowAuthError, match="Authentication failed"):
        client.list_datasets()
    
    client.close()


def test_auth_error_on_403(mock_settings):
    """测试 403 响应转换为 RagflowAuthError"""
    transport = MockTransport([
        (403, {"message": "Forbidden"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowAuthError, match="Permission denied"):
        client.get_dataset(dataset_id="ds_001")
    
    client.close()


def test_request_error_on_404(mock_settings):
    """测试 404 响应转换为 RagflowRequestError"""
    transport = MockTransport([
        (404, {"message": "Not found"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowRequestError, match="not found"):
        client.get_dataset(dataset_id="nonexistent")
    
    client.close()


def test_request_error_on_400(mock_settings):
    """测试 400 响应转换为 RagflowRequestError"""
    transport = MockTransport([
        (400, {"message": "Bad request: invalid parameters"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowRequestError, match="invalid parameters"):
        client.create_dataset(name="")
    
    client.close()


def test_request_error_on_business_error_code(mock_settings):
    """测试业务错误码非 0 转换为 RagflowRequestError"""
    transport = MockTransport([
        (200, {"code": 1001, "message": "Invalid dataset name"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowRequestError, match="Invalid dataset name"):
        client.create_dataset(name="@invalid@")
    
    client.close()


def test_server_error_on_500(mock_settings):
    """测试 500 响应转换为 RagflowServerError"""
    transport = MockTransport([
        (500, {"message": "Internal server error"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowServerError, match="Internal server error"):
        client.list_datasets()
    
    client.close()


def test_server_error_on_503(mock_settings):
    """测试 503 响应转换为 RagflowServerError"""
    transport = MockTransport([
        (503, {"message": "Service unavailable"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    with pytest.raises(RagflowServerError, match="Service unavailable"):
        client.get_dataset(dataset_id="ds_001")
    
    client.close()
```

### 7.7 边界场景测试

```python
def test_empty_dataset_list(mock_settings):
    """测试空数据集列表"""
    transport = MockTransport([
        (200, {"code": 0, "data": {"datasets": [], "total": 0}})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.list_datasets()
    
    assert len(result.datasets) == 0
    assert result.total == 0
    
    client.close()


def test_missing_data_field(mock_settings):
    """测试响应缺少 data 字段（返回空字典）"""
    transport = MockTransport([
        (200, {"code": 0, "message": "success"})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    # 应该不抛出异常，返回空数据
    result = client.list_datasets()
    assert len(result.datasets) == 0
    
    client.close()


def test_partial_dataset_fields(mock_settings):
    """测试数据集字段部分缺失（使用默认值）"""
    transport = MockTransport([
        (200, {
            "code": 0,
            "data": {
                "id": "ds_partial",
                "name": "partial_dataset",
                # chunk_method、embedding_model、created_at 缺失
            }
        })
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    result = client.create_dataset(name="partial_dataset")
    
    assert result.id == "ds_partial"
    assert result.name == "partial_dataset"
    assert result.chunk_method == ""  # 默认空字符串
    assert result.embedding_model == ""
    assert result.created_at == ""
    
    client.close()
```

### 7.8 多次调用测试

```python
def test_multiple_calls_consume_responses_in_order(mock_settings):
    """测试多次调用按顺序消耗预设响应"""
    transport = MockTransport([
        (200, {"code": 0, "data": {"id": "ds_001", "name": "dataset_1", "chunk_method": "", "embedding_model": "", "created_at": ""}}),
        (200, {"code": 0, "data": {"id": "ds_002", "name": "dataset_2", "chunk_method": "", "embedding_model": "", "created_at": ""}}),
        (200, {"code": 0, "message": "deleted"}),
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    result1 = client.get_dataset("ds_001")
    assert result1.id == "ds_001"
    
    result2 = client.get_dataset("ds_002")
    assert result2.id == "ds_002"
    
    client.delete_dataset("ds_001")
    
    assert len(transport.calls) == 3
    assert transport.calls[0] == ("GET", "/api/v1/datasets/ds_001")
    assert transport.calls[1] == ("GET", "/api/v1/datasets/ds_002")
    assert transport.calls[2] == ("DELETE", "/api/v1/datasets/ds_001")
    
    client.close()


def test_exhausted_responses_raises_error(mock_settings):
    """测试响应耗尽后再次调用抛出异常"""
    transport = MockTransport([
        (200, {"code": 0, "data": {"datasets": [], "total": 0}})
    ])
    
    client = HttpxRagflowClient(mock_settings, transport=transport)
    
    # 第一次调用成功
    result = client.list_datasets()
    assert result.total == 0
    
    # 第二次调用失败（响应已耗尽）
    with pytest.raises(RuntimeError, match="No mock response"):
        client.list_datasets()
    
    client.close()
```

## 8. 验收标准

- [x] 实现了 `MockTransport` 类（支持预设响应、记录调用）
- [x] 覆盖数据集方法（create、list、get、delete）
- [x] 覆盖文档方法（upload、list、get、delete）
- [x] 覆盖解析控制方法（start、stop）
- [x] 覆盖错误转换（401、403、404、400、5xx、业务错误码）
- [x] 覆盖边界场景（空列表、缺失字段、多次调用）
- [x] 所有测试不依赖真实网络服务
- [x] 所有测试通过（`pytest` 无失败）
- [x] 代码通过 `ruff check` 检查

## 9. 测试要求

必须运行：

```powershell
# 运行新增的测试
python -m pytest tests/test_ragflow_client_mock.py -v

# 运行所有 ragflow_client 测试
python -m pytest tests/test_ragflow_client_*.py -v

# 运行完整测试套件
python -m pytest

# 代码检查
python -m ruff check .
```

所有命令必须通过，不得跳过失败测试。

## 10. 交付物

- 测试：
  - `tests/test_ragflow_client_mock.py` (新增，约 400-500 行)

- 文档：
  - `docs/status/v0_2/status_task_v0_2_003_ragflow_client_tests.md` (生成)

## 11. 注意事项

- 本 task 只编写测试，**不修改** `packages/ragflow_client` 源代码
- 所有测试使用 `MockTransport`，不访问真实网络
- 测试文件路径使用 `tmp_path` fixture（pytest 提供）
- 错误匹配使用 `pytest.raises(..., match="...")`
- Mock Transport 响应耗尽后抛出 `RuntimeError`（这是预期行为）
- 如果测试失败，检查：
  - URL 路径是否正确（`/api/v1/datasets`）
  - 响应字段名是否匹配（`data.id` vs `data.dataset_id`）
  - 错误类型是否正确（401 → `RagflowAuthError`）
- 遵循项目 Ruff 配置：行宽 100，规则集 `E`、`F`、`I`、`UP`
