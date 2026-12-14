"""Separate iSCSI unit serials from NAA identifiers.

Revision ID: d3e8f0a2b5c4
Revises: c2d7e9f1a4b3
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.orm import Session

revision = "d3e8f0a2b5c4"
down_revision = "c2d7e9f1a4b3"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "iscsi_disks", "wwn", new_column_name="serial_id",
        existing_type=sa.String(128), existing_nullable=True,
    )

    op.add_column("iscsi_disks", sa.Column("wwn", sa.String(128), nullable=True))
    from app.models.iscsi_disk import IscsiDisks
    from app.lib.iscsi_utils import Iscsi

    with Session(bind=op.get_bind()) as session:
        disks = session.query(IscsiDisks.id, IscsiDisks.serial_id).all()
        for disk in disks:
            if not disk.serial_id:
                continue
            session.query(IscsiDisks).filter_by(id=disk.id).update(
                {"wwn": Iscsi.wwn_from_serial(disk.serial_id)},
                synchronize_session=False,
            )
        session.flush()


def downgrade():
    op.drop_column("iscsi_disks", "wwn")
    op.alter_column(
        "iscsi_disks", "serial_id", new_column_name="wwn",
        existing_type=sa.String(128), existing_nullable=True,
    )
