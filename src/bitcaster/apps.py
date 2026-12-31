from flags.conditions.registry import _conditions

from django.apps import AppConfig
from django.conf import settings


class Config(AppConfig):
    verbose_name = "Bitcaster"
    name = "bitcaster"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        from .utils.sentry import init_sentry

        # Not in the settings fragment: django.conf.settings is not usable until the settings module is fully loaded.
        if settings.SENTRY_DSN:
            init_sentry()

        from . import checks  # noqa
        from . import handlers as global_handlers  # noqa
        from .cache import handlers as cache_handlers  # noqa
        from .admin import register  # noqa
        from .utils import flags  # noqa

        for cond in ["parameter", "path matches", "after date", "before date", "anonymous"]:
            if cond in _conditions:  # pragma: no branch
                del _conditions[cond]
