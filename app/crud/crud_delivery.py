from typing import List
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.delivery import Delivery, DeliveryStatus
from app.schemas.delivery import DeliveryCreate, DeliveryUpdate

class CRUDDelivery(CRUDBase[Delivery, DeliveryCreate, DeliveryUpdate]):
    def get_pending_deliveries(self, db: Session) -> List[Delivery]:
        return db.query(Delivery).filter(
            Delivery.status == DeliveryStatus.PENDING
        ).all()

    def get_by_status(self, db: Session, *, status: DeliveryStatus) -> List[Delivery]:
        return db.query(Delivery).filter(Delivery.status == status).all()

    def update_status(
        self, db: Session, *, delivery_id: int, status: DeliveryStatus
    ) -> Delivery:
        delivery = self.get(db, id=delivery_id)
        if delivery:
            delivery.status = status
            db.add(delivery)
            db.commit()
            db.refresh(delivery)
        return delivery

delivery = CRUDDelivery(Delivery)