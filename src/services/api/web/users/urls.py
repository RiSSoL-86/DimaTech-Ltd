from fastapi import APIRouter, Depends, status

from services.api.common.dependencies import require_admin
from services.api.web.users.handlers import (
    create_user,
    delete_user,
    get_me,
    get_user,
    list_users,
    update_me,
    update_user,
)

router = APIRouter(prefix="/users", tags=["users"])
router.add_api_route("/me", get_me, methods=["GET"])
router.add_api_route("/me", update_me, methods=["PATCH"])
router.add_api_route(
    "",
    list_users,
    methods=["GET"],
    dependencies=[Depends(require_admin)],
)
router.add_api_route(
    "",
    create_user,
    methods=["POST"],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)],
)
router.add_api_route(
    "/{user_id}",
    get_user,
    methods=["GET"],
    dependencies=[Depends(require_admin)],
)
router.add_api_route(
    "/{user_id}",
    update_user,
    methods=["PATCH"],
    dependencies=[Depends(require_admin)],
)
router.add_api_route(
    "/{user_id}",
    delete_user,
    methods=["DELETE"],
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_admin)],
)
