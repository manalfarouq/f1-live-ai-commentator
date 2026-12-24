from .commentary import router as commentary_router
from .f1_data_router import router as f1_data_router
from .prediction_router import router as prediction_router
from .video_router import router as video_router

__all__ = ["commentary_router", "f1_data_router", "prediction_router", "video_router"]
