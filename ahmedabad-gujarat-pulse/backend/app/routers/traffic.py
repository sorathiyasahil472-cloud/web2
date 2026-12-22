from fastapi import APIRouter

from app.services.civic_service import TrafficService

router = APIRouter(prefix="/traffic", tags=["Traffic & Transit"])


@router.get("")
def get_traffic_updates():
    return TrafficService().get_traffic_and_transit()


@router.get("/civic-widgets")
def get_civic_widgets():
    return TrafficService().get_civic_widgets()
