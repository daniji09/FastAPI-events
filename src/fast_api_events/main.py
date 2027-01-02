from fastapi import FastAPI, Body, Path, status, HTTPException
from pydantic import BaseModel, HttpUrl, Field, EmailStr
from enum import StrEnum
from typing import Annotated
from uuid import UUID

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
    uid: UUID = Field(title='UID', description="User's ID")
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

@app.get("/users", status_code=status.HTTP_200_OK)
async def list_users() -> dict[str, list[User]]:
    return {"users": USERS}

@app.get("/users/{uid}", status_code=status.HTTP_200_OK)
async def get_user(uid: Annotated[UUID, Path(
        openapi_examples={
            "normal":{
                "summary": "A normal example.",
                "description": "A normal uid that is valid for editing its information in the platform.",
                "value": "550e8400-e29b-41d4-a716-446655440000",
            },
            "invalid":{
                "summary": "An invalid example.",
                "description": "An invalid uid which information must not be edited in the platform.",
                "value": "d",
            }
        }
    )],) -> User:
    for u in USERS:
        if u["uid"] == uid:
            return u
    raise HTTPException(status_code=404, detail=f"User {uid} not found.")

@app.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(user: Annotated[User, Body(
    openapi_examples={
        "normal":{
            "summary": "A normal example.",
            "description": "A normal User that is valid for adding into the platform.",
            "value": {
                "uid": "550e8400-e29b-41d4-a716-446655440000",
                "username": "daniji09",
                "name": "Daniel", 
                "surnames": "Jiménez Caballero", 
                "email": "daanieljimenezc@gmail.com", 
                "age": 22, 
                "phone": "610000000", 
                "notifications": False,
                "preferred_cities": ["Madrid"],
                "profile_picture": {
                        "url": "https://example.com/",
                        "name": "daniji09 profile picture"
                    },
                "membership": UserMembership.standard
            }
        },
        "invalid":{
            "summary": "An invalid example.",
            "description": "An invalid User that must not be added to the platform.",
            "value": {
                "uid": "0",
                "username": "d",
                "name": "Daniel", 
                "email": "??daanieljimenezc@gmail.2...2..2.2.2a", 
                "age": 250, 
                "phone": "610000000", 
                "notifications": False,
                "preferred_cities": ["Madrid"],
                "profile_picture": None,
                "membership": UserMembership.standard
            }
        }
    }
)]) -> User:
    USERS.append(user.model_dump())
    return user

# This endpoint will be deleted: it will be used for creating users and for practicing path and query params.
@app.post("/users-test/{uid}", status_code=status.HTTP_201_CREATED) 
async def create_user_alt(uid: UUID, username: str, name: str, surnames: str, email: str, age: int, membership: UserMembership) -> User:
    USERS.append({
        "uid": uid,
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

@app.put("/users/{uid}", status_code=status.HTTP_200_OK)
async def update_user(
    uid: Annotated[UUID, Path(
        openapi_examples={
            "normal":{
                "summary": "A normal example.",
                "description": "A normal uid that is valid for editing its information in the platform.",
                "value": "550e8400-e29b-41d4-a716-446655440000",
            },
            "invalid":{
                "summary": "An invalid example.",
                "description": "An invalid uid which information must not be edited in the platform.",
                "value": "d",
            }
        }
    )], 
    user: Annotated[User, Body(
        openapi_examples={
            "normal":{
                "summary": "A normal example.",
                "description": "A normal User that is valid for editing its information in the platform.",
                "value": {
                    "uid": "550e8400-e29b-41d4-a716-446655440000",
                    "username": "daniji09",
                    "name": "Daniel", 
                    "surnames": "Jiménez Caballero", 
                    "email": "daanieljimenezc@gmail.com", 
                    "age": 22, 
                    "phone": "610000000", 
                    "notifications": False,
                    "preferred_cities": ["Madrid"],
                    "profile_picture": {
                            "url": "https://example.com/",
                            "name": "daniji09 profile picture"
                        },
                    "membership": UserMembership.standard
                }
            },
            "invalid":{
                "summary": "An invalid example.",
                "description": "An invalid User which information must not be edited in the platform.",
                "value": {
                    "uid": 0,
                    "username": "d",
                    "name": "Daniel", 
                    "email": "??daanieljimenezc@gmail.2...2..2.2.2a", 
                    "age": 250, 
                    "phone": "610000000", 
                    "notifications": False,
                    "preferred_cities": ["Madrid"],
                    "profile_picture": None,
                    "membership": UserMembership.standard
                }
            }
        }
    )]
) -> User:
    for i, u in enumerate(USERS):
        if u["uid"] == uid:
            USERS[i] = user.model_dump()
            return USERS[i]
    raise HTTPException(status_code=404, detail=f"User {uid} not found.")
        
@app.delete("/users/{uid}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(uid: Annotated[UUID, Path(
    openapi_examples={
        "normal":{
            "summary": "A normal example.",
            "description": "A normal uid that is valid for deleting from the platform.",
            "value": "550e8400-e29b-41d4-a716-446655440000",
        },
        "invalid":{
            "summary": "An invalid example.",
            "description": "An invalid uid which must not be deleted from the platform.",
            "value": "d",
        }
    }
)]) -> None:
    for i, u in enumerate(USERS):
        if u["uid"] == uid:
            USERS.pop(i)
            return {}
    raise HTTPException(status_code=404, detail=f"User {uid} not found.")