
from sqlalchemy.orm import joinedload

from app.extensions.database import db
from app.models import Project


def create_project(
    *,
    project_title: str,
    customer_id: int,
    supplier_id: int,
    project_code: str | None = None,
    nickname: str | None = None,
    status: str | None = None,
) -> Project:
    project = Project(
        project_title=project_title,
        customer_id=customer_id,
        supplier_id=supplier_id,
        project_code=project_code,
        nickname=nickname,
        status=status,
    )

    db.session.add(project)
    db.session.flush()

    return project


def get_project(project_id: int) -> Project | None:
    return db.session.execute(
        db.select(Project)
        .options(
            joinedload(Project.customer),
            joinedload(Project.supplier),
        )
        .filter_by(id=project_id)
    ).scalars().first()


def list_projects() -> list[Project]:
    return db.session.execute(
        db.select(Project)
        .options(
            joinedload(Project.customer),
            joinedload(Project.supplier),
        )
        .order_by(Project.id.desc())
    ).scalars().unique().all()


def update_project(project: Project) -> Project:
    db.session.flush()

    return project

