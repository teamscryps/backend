"""add_angel_one_fields

Revision ID: f5b5f0457388
Revises: a1d6090050c2
Create Date: 2025-09-16 15:00:07.626970

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f5b5f0457388'
down_revision: Union[str, Sequence[str], None] = 'a1d6090050c2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


"""add_angel_one_fields

Revision ID: f5b5f0457388
Revises: a1d6090050c2
Create Date: 2025-09-16 15:00:07.626970

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f5b5f0457388'
down_revision: Union[str, Sequence[str], None] = 'a1d6090050c2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Add Angel One specific fields to users table
    op.add_column('users', sa.Column('client_code', sa.String(), nullable=True))
    op.add_column('users', sa.Column('pin', sa.String(), nullable=True))
    op.add_column('users', sa.Column('totp_token', sa.String(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    # Remove Angel One specific fields from users table
    op.drop_column('users', 'totp_token')
    op.drop_column('users', 'pin')
    op.drop_column('users', 'client_code')
