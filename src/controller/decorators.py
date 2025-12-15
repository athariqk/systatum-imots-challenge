from ratelimit import limits as _limits

from ..core.config import get_settings

def limits(*dargs, **dkwargs):
    if get_settings().rate_limit_enabled:
        return _limits(*dargs, **dkwargs)

    def noop(func):
        return func

    return noop
