from fastapi import FastAPI
from pydantic import BaseModel, HttpUrl, Field, EmailStr
from enum import StrEnum

app = FastAPI()

# Internal data (will be replaced by a DB)
USERS = []

# User membership
class UserMembership(StrEnum):
    standard = "standard"
    pro = "pro"
    ultra = "ultra"

# Image model
class Image(BaseModel):
    url: HttpUrl = Field(title="URL", description="Image URL.")
    name: str = Field(title="Image", description="Image name.")

# Users model
class User(BaseModel):
    username: str = Field(title="Username", description="User's username, used as ID.", max_length=30, min_length=3)
    name: str = Field(title="Name", description="User's name for identification.", max_length=100, min_length=2)
    surnames: str = Field(title="Surnames", description="User's surname(s) for identification.", max_length=300, min_length=2)
    email: EmailStr = Field(title="E-mail", description="User's e-mail for authentication and communication.")
    age: int = Field(title="Age", description="User's age for age-limited events.", gt=12, lt=150)
    phone: str | None = Field(default=None, title="Phone number", description="User's phone number for communication.", pattern="^[679]{1}[0-9]{8}$")
    notifications: bool = Field(default=False, title="Notifications activated", description="User's decision on activate notifications.")
    preferred_cities: set[str] = Field(default=set(), title="Preferred cities", description="User's favorite cities, so only events in those will be recommended.")
    profile_picture: Image | None = Field(default=None, title="Profile picture", description="User's profile picture.")
    membership: UserMembership = Field(default=UserMembership.standard, title="Membership", description="User's membership status.")

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/users")
async def list_users():
    return {"users": USERS}

@app.post("/users")
async def create_user(user: User):
    USERS.append(user.model_dump())
    return user

# This endpoint will be deleted: it will be used for creating users and for practicing path and query params.
@app.post("/users-test/{name}")
async def create_user_alt(username: str, name: str, surnames: str, email: str, age: int, membership: UserMembership):
    USERS.append({
        "username": username,
        "name": name, 
        "surnames": surnames, 
        "email": email, 
        "age": age, 
        "phone": None, 
        "notifications": False,
        "preferred_cities": [],
        "profile_picture": None,
        "membership": membership
        })
    return USERS[-1]

@app.put("/users/{username}")
async def update_user(username: str, user: User):
    for i, u in enumerate(USERS):
        if u["username"] == username:
            USERS[i] = user.model_dump()
            return USERS[i]
        
@app.delete("/users/{username}")
async def delete_user(username: str):
    for i, u in enumerate(USERS):
        if u["username"] == username:
            USERS.pop(i)
            return {}