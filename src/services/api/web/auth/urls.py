from fastapi import APIRouter, Depends, status

from services.api.common.dependencies import verify_admin_api_key
from services.api.web.auth.handlers import (
    admin_signup,
    logout,
    refresh,
    signin,
    user_signup,
)

router = APIRouter(prefix="/auth", tags=["auth"])
router.add_api_route(
    "/user/signup/",
    user_signup,
    methods=["POST"],
    status_code=status.HTTP_201_CREATED,
)
router.add_api_route(
    "/admin/signup/",
    admin_signup,
    methods=["POST"],
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_admin_api_key)],
)
router.add_api_route("/signin/", signin, methods=["POST"])
router.add_api_route("/refresh/", refresh, methods=["POST"])
router.add_api_route(
    "/logout/",
    logout,
    methods=["POST"],
    status_code=status.HTTP_204_NO_CONTENT,
)
