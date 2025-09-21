import sqlalchemy as sa
from sqlalchemy import Column, String, Integer, ForeignKey, TIMESTAMP, Text, DECIMAL, Identity, Table, Float, ARRAY
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "%(table_name)s_%(column_0_name)s_key",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "%(table_name)s_%(column_0_name)s_fkey",
    "pk": "%(table_name)s_pkey",
}

metadata = sa.MetaData(naming_convention=convention)
Base = declarative_base(metadata=metadata)
NOW_AT_UTC = sa.text("timezone('utc', now())")

place_tag_association = Table(
    "place_tag_association",
    Base.metadata,
    Column("place_id", Integer, ForeignKey("places.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
)

class TimestampMixin:
    created_at = Column(TIMESTAMP(timezone=False), server_default=NOW_AT_UTC, nullable=False)
    updated_at = Column(TIMESTAMP(timezone=False), server_default=NOW_AT_UTC, nullable=False, onupdate=NOW_AT_UTC)


class SoftDeleteMixin:
    deleted_at = Column(TIMESTAMP(timezone=False), nullable=True, index=True)


class Tag(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "tags"
    id = Column(Integer, Identity(), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)

    places = relationship("Place", secondary=place_tag_association, back_populates="tags")


class Role(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "roles"
    id = Column(Integer, Identity(), primary_key=True)
    name = Column(String(100), unique=True, nullable=False)


class Review(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "reviews"
    id = Column(Integer, Identity(), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    place_id = Column(Integer, ForeignKey("places.id", ondelete="CASCADE"), nullable=False)
    rating = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)

    user = relationship("User", back_populates="reviews")
    place = relationship("Place", back_populates="reviews")


class Place(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(String(255), nullable=False)
    longitude = Column(Float, nullable=False)
    latitude = Column(Float, nullable=False)
    description = Column(Text, nullable=True)
    route = Column(Text, nullable=True)
    type = Column(String(50), nullable=False)
    event_date = Column(TIMESTAMP(timezone=True), nullable=True, default=None)

    images = Column(ARRAY(String), nullable=True)

    reviews = relationship("Review", back_populates="place", cascade="all, delete-orphan")
    tags = relationship("Tag", secondary=place_tag_association, back_populates="places", lazy="selectin")


class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"
    id = Column(Integer, Identity(), primary_key=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(100), nullable=False)
    role_id = Column(Integer, ForeignKey("roles.id", ondelete="SET NULL"), nullable=True)
    refresh_token = Column(String(512), nullable=True)

    role = relationship("Role")
    reviews = relationship("Review", back_populates="user", cascade="all, delete-orphan")
    profile = relationship("UserProfile", back_populates="user", uselist=False)

class UserProfile(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "user_profiles"
    id = Column(Integer, Identity(), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    user = relationship("User", back_populates="profile")
    images = Column(ARRAY(String), nullable=True)


class Story(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "stories"
    id = Column(Integer, Identity(), primary_key=True)
    description = Column(Text, nullable=False)
    images = Column(ARRAY(String), nullable=True)





