from typing import List, Optional
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.driver import Driver, DriverStatus
from app.schemas.driver import DriverCreate, DriverUpdate

class CRUDDriver(CRUDBase[Driver, DriverCreate, DriverUpdate]):
    def get_by_user_id(self, db: Session, *, user_id: int) -> Optional[Driver]:
        return db.query(Driver).filter(Driver.user_id == user_id).first()

    def get_available_drivers(self, db: Session) -> List[Driver]:
        return db.query(Driver).filter(
            Driver.status == DriverStatus.AVAILABLE,
            Driver.is_verified == True
        ).all()

    def get_by_phone(self, db: Session, *, phone: str) -> Optional[Driver]:
        return db.query(Driver).filter(Driver.phone == phone).first()

    def update_location(
        self, db: Session, *, driver_id: int, latitude: float, longitude: float
    ) -> Optional[Driver]:
        driver = self.get(db, id=driver_id)
        if driver:
            driver.current_latitude = latitude
            driver.current_longitude = longitude
            db.add(driver)
            db.commit()
            db.refresh(driver)
        return driver

    def update_status(
        self, db: Session, *, driver_id: int, status: DriverStatus
    ) -> Optional[Driver]:
        driver = self.get(db, id=driver_id)
        if driver:
            driver.status = status
            db.add(driver)
            db.commit()
            db.refresh(driver)
        return driver

driver = CRUDDriver(Driver)