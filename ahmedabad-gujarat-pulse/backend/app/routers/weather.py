from fastapi import APIRouter

from app.services.civic_service import WeatherService

router = APIRouter(prefix="/weather", tags=["Weather"])


@router.get("")
@router.get("/ahmedabad")
def get_ahmedabad_weather():
    return WeatherService().get_ahmedabad_weather()
