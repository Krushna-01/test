from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class DesktopLoginRequest(BaseModel):
    username: str
    password: str


class DesktopTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_role: str
    user_id: int
    employee_id: Optional[str] = None
    employee_db_id: Optional[int] = None
    full_name: Optional[str] = None


class ActivityLogItem(BaseModel):
    employee_id: int
    app_name: str
    window_title: Optional[str] = ""
    start_time: datetime
    end_time: datetime
    duration_seconds: int = 0
    is_productive: bool = True
    category: str = "other"


class ActivityBatchRequest(BaseModel):
    items: list[ActivityLogItem]


class FileLogCreate(BaseModel):
    employee_id: int
    filename: str
    original_path: Optional[str] = ""
    client_group_id: Optional[int] = None
    department_id: Optional[int] = None
    sub_client_id: Optional[int] = None
    project_id: Optional[int] = None
    opened_at: datetime
    dropbox_path: Optional[str] = ""
    file_ext: Optional[str] = ""


class FileLogCloseRequest(BaseModel):
    closed_at: datetime
    duration_seconds: Optional[int] = None


class FileClassifyRequest(BaseModel):
    activity_id: Optional[int] = None
    employee_id: Optional[int] = None
    filename: Optional[str] = None
    department_id: Optional[int] = None
    sub_client_id: Optional[int] = None
    project_id: Optional[int] = None
    client_group_id: Optional[int] = None


class DropboxFolderRequest(BaseModel):
    path: str


class DropboxUploadRequest(BaseModel):
    employee_id: int
    upload_id: Optional[int] = None
    filename: str
    dropbox_path: str
    status: str = "queued"
    error_message: Optional[str] = None


class RetryUploadRequest(BaseModel):
    upload_id: int


class SimpleOption(BaseModel):
    id: int
    name: str


class DropboxStatusResponse(BaseModel):
    total: int
    queued: int
    uploaded: int
    failed: int


class FileLogResponse(BaseModel):
    id: int
    status: str = Field(default="opened")
