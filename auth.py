from jose import jwt

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

def create_token(email):
    data = {"sub": email}

    token = jwt.encode(
        data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token