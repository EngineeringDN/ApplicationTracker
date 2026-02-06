from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, ForeignKey, Date
from extension import db
import datetime


class Job(db.Model):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False)
    company: Mapped["Company"] = relationship(back_populates="jobs")
    role: Mapped[str | None] = mapped_column(String(50), nullable=False)
    url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    dispatchDate: Mapped[datetime.date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(30), nullable=False)

class Company(db.Model):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    name_ident: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    location: Mapped[str] = mapped_column(String(50), nullable=False)
    jobs: Mapped[list["Job"]] = relationship(back_populates="company")


    @classmethod
    def get_or_create(cls, name_input, location=None):
        if not name_input:
            return None
        clean_name = name_input.strip()
        clean_ident = clean_name.lower()
        search = db.select(Company).where(Company.name_ident == clean_ident)
        result = db.session.execute(search)
        existing = result.scalars().first()

        if existing:
            if not existing.location and location:
                existing.location = location.strip()
            return existing
        
        new_company = cls(
            name=clean_name,
            name_ident=clean_ident,
            location=location.strip()
        )

        return new_company