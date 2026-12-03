import logging
from rest_framework.views import exception_handler
logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        logger.exception("Unhandled API exception", exc_info=exc)
        return response
    if response.status_code >= 500:
        logger.error("API server error: %s", exc)
    return response
