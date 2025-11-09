

from fastapi import HTTPException, status


def require_admin():
    isAdmin = True
    # Placeholder for admin role verification dependency
    # in this implementatiob you can see I am returning the token
    # but typically I would  add the parsed token/ verified authenticated object to the context
    # so that it is accessible elsewhere down the chain easily 
    if isAdmin:
        return "this-would-be-the-token"
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN
        )
