from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field, EmailStr


app = FastAPI()

# Temporary in-memory database
# email -> password
users: dict[str, str] = {}


# --------------------------------------------------
# 1. Request Model
# --------------------------------------------------

class UserCreate(BaseModel):

    email: EmailStr

    password: str = Field(min_length=8)


# --------------------------------------------------
# 2. Response Model
# --------------------------------------------------

class UserOut(BaseModel):

    email: EmailStr


# --------------------------------------------------
# 3. CREATE USER - POST
# --------------------------------------------------

@app.post(
    "/users",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED
)
def create_user(user: UserCreate):

    # Check whether email already exists
    if user.email in users:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Store user
    users[user.email] = user.password

    # Return only email, not password
    return UserOut(email=user.email)


# --------------------------------------------------
# 4. GET SINGLE USER - GET (Path Parameter)
# --------------------------------------------------

@app.get(
    "/users/{email}", #/users/{email} → Path parameter.
    response_model=UserOut
)
def get_user_email(email: EmailStr):

    # Check whether user exists
    if email not in users:

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserOut(email=email)


# --------------------------------------------------
# 5. GET ALL USERS - GET
# --------------------------------------------------

@app.get(
    "/users",
    response_model=list[UserOut]
)
def get_users():

    # Convert dictionary keys into a list of users
    return [
        UserOut(email=email)
        for email in users
    ]




# Concept ->	Purpose
#Path Parameter: @app.get("/users/{user_id}") a variable passed directly inside the URL path

# Query Parameters: Query parameters are passed after ? in the URL.
# GET http://127.0.0.1:8000/products?category=electronics&limit=5
# They are generally used for filtering, searching, sorting and pagination.

# Path parameters identify a specific resource, whereas query parameters filter, sort, or customize the retrieved data.
# - Path parameter: Which resource do you want?
# - Query parameter: How do you want to filter or customize the resource?

# BaseModel:	    Defines request/response data structure
# Field():	        Adds validation constraints
# EmailStr:	        Validates email format
# response_model:	Controls response structure
# HTTPException:	Raises HTTP errors
# status:	        Provides standard HTTP status codes
# Path Parameter:	Identifies a particular resource
# list[UserOut]:	Defines a list of response objects