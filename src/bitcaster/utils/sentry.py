import logging

import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

from django.conf import settings

logger = logging.getLogger(__name__)


def init_sentry(raise_exception: bool = False) -> bool:
    try:
        sentry_sdk.init(
            dsn=settings.SENTRY_DSN,
            environment=settings.SENTRY_ENVIRONMENT,
            send_default_pii=True,
            enable_tracing=True,
            integrations=[
                DjangoIntegration(),
            ],
        )
        return True
    except Exception:
        if raise_exception:
            raise
        logger.exception("Unable to initialise Sentry")
        return False
