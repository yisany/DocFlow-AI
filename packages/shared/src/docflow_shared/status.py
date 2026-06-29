from enum import StrEnum


class JobStatus(StrEnum):
    """解析任务状态：描述单个 parse job 从创建到完成或失败的生命周期。"""

    UPLOADED = "uploaded"  # 解析任务已创建，等待 Worker 执行。
    PARSING = "parsing"  # Worker 正在执行文档解析。
    CANCEL = "cancel"  # 解析任务已取消，不再继续执行。
    DONE = "done"  # 解析任务已成功完成并生成产物。
    FAIL = "fail"  # 解析任务执行失败，需要查看错误信息或重试。


class IndexingStatus(StrEnum):
    """入库处理状态：描述文档版本提交到知识库后的处理进度。"""

    UNSTART = "unstart"  # 入库记录已创建，尚未提交到外部知识库。
    RUNNING = "running"  # 文档正在提交或等待外部知识库处理。
    CANCEL = "cancel"  # 入库记录已取消或被新记录替代。
    DONE = "done"  # 外部知识库已完成文档处理。
    FAIL = "fail"  # 入库处理失败，需要查看错误信息或重试。


class DocumentStatus(StrEnum):
    """文档聚合状态：汇总上传、解析和入库处理流程对文档的当前影响。"""

    UPLOADED = "uploaded"  # 已上传
    UPLOAD_FAIL = "upload_fail"  # 上传失败
    PARSING = "parsing"  # 解析中
    PARSED = "parsed"  # 解析成功
    PARSE_FAIL = "parse_fail"  # 解析失败
    PROCESSING = "processing"  # 入库中
    COMPLETED = "completed"  # 已入库
    PROCESS_FAIL = "process_fail"  # 入库失败


class ArtifactKind(StrEnum):
    MARKDOWN = "markdown"
    JSON = "json"
    IMAGE = "image"
    ZIP = "zip"
    OTHER = "other"


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class MessageStatus(StrEnum):
    PENDING = "pending"
    STREAMING = "streaming"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class UserAction(StrEnum):
    NONE = "none"
    REUPLOAD_FILE = "reupload_file"
    CHANGE_PROFILE = "change_profile"
    REDUCE_FILE_SIZE = "reduce_file_size"
    CHECK_FILE_ENCODING = "check_file_encoding"
    CONTACT_ADMIN = "contact_admin"
    RETRY_LATER = "retry_later"
