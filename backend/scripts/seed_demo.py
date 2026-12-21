
from sqlalchemy import select

from app.database import SessionLocal
from app.models import District
from app.institution_models import Mandal


def main():
    with SessionLocal() as db:
        district = db.scalar(
            select(District).where(
                District.name == "Guntur"
            )
        )

        if district is None:
            district = District(
                name="Guntur",
                state="Andhra Pradesh"
            )

            db.add(district)
            db.flush()

        mandal = db.scalar(
            select(Mandal).where(
                Mandal.code == "DEMO-GNT-001"
            )
        )

        if mandal is None:
            mandal = Mandal(
                district_id=district.id,
                name="Guntur East",
                code="DEMO-GNT-001",
                is_active=True
            )

            db.add(mandal)

        db.commit()

        print("Demo district and mandal created.")
        print("District ID:", district.id)
        print("Mandal ID:", mandal.id)


if __name__ == "__main__":
    main()
