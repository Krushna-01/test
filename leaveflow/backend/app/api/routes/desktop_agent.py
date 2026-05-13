from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from ...core.database import get_db
from ...core.security import get_current_user
from ...models.models import (
    AppActivityLog,
    ClientGroup,
    DropboxUploadLog,
    FileActivityLog,
    FilingDepartment,
    Project,
    SubDepartment,
)
from ...schemas.desktop import (
    ActivityBatchRequest,
    DropboxFolderRequest,
    DropboxStatusResponse,
    DropboxUploadRequest,
    FileClassifyRequest,
    FileLogCloseRequest,
    FileLogCreate,
    FileLogResponse,
    RetryUploadRequest,
)

router = APIRouter(tags=["Desktop Agent"])


@router.get("/health")
def agent_health():
    return {"status": "ok"}


@router.post("/activity/app-log")
def create_activity_batch(
    body: ActivityBatchRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    created = 0
    for item in body.items:
        db.add(AppActivityLog(**item.model_dump()))
        created += 1
    db.commit()
    return {"created": created}


@router.post("/files/log", response_model=FileLogResponse)
def create_file_log(
    body: FileLogCreate,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    row = FileActivityLog(**body.model_dump(), status="opened")
    db.add(row)
    db.commit()
    db.refresh(row)
    return FileLogResponse(id=row.id, status=row.status)


@router.patch("/files/log/{activity_id}/close")
def close_file_log(
    activity_id: int,
    body: FileLogCloseRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    row = db.query(FileActivityLog).filter(FileActivityLog.id == activity_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="File activity not found")
    row.closed_at = body.closed_at
    row.duration_seconds = body.duration_seconds
    row.status = "closed"
    db.commit()
    return {"success": True}


@router.post("/files/classify")
def classify_file(
    body: FileClassifyRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    if not body.activity_id:
        return {"success": True, "updated": False}

    row = db.query(FileActivityLog).filter(FileActivityLog.id == body.activity_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="File activity not found")

    row.client_group_id = body.client_group_id
    row.department_id = body.department_id
    row.sub_client_id = body.sub_client_id
    row.project_id = body.project_id
    row.status = "classified"
    db.commit()
    return {"success": True, "updated": True}


@router.get("/client-hierarchy/dropdowns")
def client_hierarchy_dropdowns(
    client_group_id: int | None = Query(None),
    department_id: int | None = Query(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    groups = (
        db.query(ClientGroup)
        .filter(ClientGroup.is_active == True)
        .order_by(ClientGroup.name.asc())
        .all()
    )
    payload = {
        "client_groups": [{"id": row.id, "name": row.name} for row in groups],
        "departments": [],
        "sub_clients": [],
    }
    if client_group_id:
        departments = (
            db.query(FilingDepartment)
            .filter(
                FilingDepartment.client_group_id == client_group_id,
                FilingDepartment.is_active == True,
            )
            .order_by(FilingDepartment.name.asc())
            .all()
        )
        payload["departments"] = [{"id": row.id, "name": row.name} for row in departments]
    if client_group_id and department_id:
        sub_clients = (
            db.query(SubDepartment)
            .filter(
                SubDepartment.client_group_id == client_group_id,
                SubDepartment.department_id == department_id,
                SubDepartment.is_active == True,
            )
            .order_by(SubDepartment.name.asc())
            .all()
        )
        payload["sub_clients"] = [{"id": row.id, "name": row.name} for row in sub_clients]
    return payload


@router.get("/projects/for-agent")
def projects_for_agent(
    sub_client_id: int = Query(...),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    rows = (
        db.query(Project)
        .filter(Project.sub_client_id == sub_client_id, Project.is_active == True)
        .order_by(Project.name.asc())
        .all()
    )
    return [{"id": row.id, "name": row.name} for row in rows]


@router.post("/dropbox/create-folder")
def create_dropbox_folder(
    body: DropboxFolderRequest,
    _=Depends(get_current_user),
):
    return {"success": True, "path": body.path}


@router.post("/dropbox/upload")
def log_dropbox_upload(
    body: DropboxUploadRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    row = DropboxUploadLog(**body.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "status": row.status}


@router.get("/dropbox/status", response_model=DropboxStatusResponse)
def dropbox_status(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    total = db.query(func.count(DropboxUploadLog.id)).scalar() or 0
    queued = (
        db.query(func.count(DropboxUploadLog.id))
        .filter(DropboxUploadLog.status.in_(["queued", "uploading"]))
        .scalar()
        or 0
    )
    uploaded = (
        db.query(func.count(DropboxUploadLog.id))
        .filter(DropboxUploadLog.status == "uploaded")
        .scalar()
        or 0
    )
    failed = (
        db.query(func.count(DropboxUploadLog.id))
        .filter(DropboxUploadLog.status == "failed")
        .scalar()
        or 0
    )
    return DropboxStatusResponse(total=total, queued=queued, uploaded=uploaded, failed=failed)


@router.post("/upload/retry")
def retry_upload(
    body: RetryUploadRequest,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    row = db.query(DropboxUploadLog).filter(DropboxUploadLog.id == body.upload_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Upload not found")
    row.retry_count += 1
    row.status = "queued"
    row.error_message = None
    db.commit()
    return {"success": True, "id": row.id, "retry_count": row.retry_count}
