from fastapi.routing import APIRoute

from app.api.dependencies.auth import get_current_user
from app.api.routers.instrument_label import issue_label_batch, router
from app.api.security.csrf import require_csrf


def test_issue_label_batch_requires_authentication_and_csrf() -> None:
    route = next(
        route
        for route in router.routes
        if isinstance(route, APIRoute) and route.endpoint is issue_label_batch
    )
    dependencies = [dependency.call for dependency in route.dependant.dependencies]

    assert get_current_user in dependencies
    assert require_csrf in dependencies



def test_request_label_print_requires_authentication_and_csrf() -> None:
    from app.api.routers.instrument_label import request_label_print

    route = next(
        route
        for route in router.routes
        if isinstance(route, APIRoute) and route.endpoint is request_label_print
    )
    dependencies = [dependency.call for dependency in route.dependant.dependencies]

    assert get_current_user in dependencies
    assert require_csrf in dependencies
