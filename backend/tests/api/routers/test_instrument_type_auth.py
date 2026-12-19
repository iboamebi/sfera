from uuid import uuid4

from fastapi.routing import APIRoute

from app.api.dependencies.auth import get_current_user
from app.api.routers.instrument_type import (
    archive_instrument_type,
    create_instrument_type,
    restore_instrument_type,
    router,
    update_instrument_type,
)
from app.api.security.csrf import require_csrf
from app.domains.user.entities.user import User
from app.domains.user.value_objects.user_role import UserRole
from app.schemas.instrument_type import InstrumentTypeUpdate


def get_route_dependencies(endpoint: object) -> list[object]:
    route = next(
        route
        for route in router.routes
        if isinstance(route, APIRoute) and route.endpoint is endpoint
    )
    return [dependency.call for dependency in route.dependant.dependencies]


def test_create_instrument_type_requires_authentication_and_csrf() -> None:
    dependencies = get_route_dependencies(create_instrument_type)

    assert get_current_user in dependencies
    assert require_csrf in dependencies


def test_update_instrument_type_requires_authentication_and_csrf() -> None:
    dependencies = get_route_dependencies(update_instrument_type)

    assert get_current_user in dependencies
    assert require_csrf in dependencies


def test_archive_instrument_type_requires_authentication_and_csrf() -> None:
    dependencies = get_route_dependencies(archive_instrument_type)

    assert get_current_user in dependencies
    assert require_csrf in dependencies


def test_restore_instrument_type_requires_authentication_and_csrf() -> None:
    dependencies = get_route_dependencies(restore_instrument_type)

    assert get_current_user in dependencies
    assert require_csrf in dependencies


def test_update_instrument_type_passes_authenticated_user_to_application_service() -> (
    None
):
    instrument_type_id = uuid4()
    user = User(
        id=uuid4(),
        username="admin",
        password_hash="hash",
        role=UserRole.ADMIN,
    )

    class FakeInstrumentTypeService:
        received_user: User | None = None

        def update(self, command: object, received_user: User) -> object:
            assert command.instrument_type_id == instrument_type_id
            assert command.name == "Updated type"
            self.received_user = received_user
            return object()

    service = FakeInstrumentTypeService()
    result = update_instrument_type(
        instrument_type_id=instrument_type_id,
        data=InstrumentTypeUpdate(name="Updated type"),
        user=user,
        service=service,
    )

    assert result is not None
    assert service.received_user is user
