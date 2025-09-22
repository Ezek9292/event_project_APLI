from dependencies.authn import authenticated_user
from typing import Annotated, Any
from fastapi import Depends, HTTPException, status


def has_roles(roles):
    def check_roles(user: Annotated[Any, Depends(authenticated_user)]):
        if user["roles"] not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"User does not have {roles} frole")
    return check_roles    