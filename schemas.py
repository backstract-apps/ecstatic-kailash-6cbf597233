from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Users(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    name: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    name: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Bugs(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    assignee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadBugs(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    assignee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Comments(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    body: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadComments(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    body: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ActivityLogs(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    actor_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadActivityLogs(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    actor_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostBugs(BaseModel):
    title: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    assignee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBugsId(BaseModel):
    id: Union[int, float] = Field(...)
    title: Optional[str]=None
    description: Optional[str]=None
    status: Optional[str]=None
    assignee_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostComments(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    body: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutCommentsId(BaseModel):
    id: Union[int, float] = Field(...)
    bug_id: Optional[Union[int, float]]=None
    author_id: Optional[Union[int, float]]=None
    body: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostActivityLogs(BaseModel):
    bug_id: Optional[Union[int, float]]=None
    actor_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutActivityLogsId(BaseModel):
    id: Union[int, float] = Field(...)
    bug_id: Optional[Union[int, float]]=None
    actor_id: Optional[Union[int, float]]=None
    action: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: Optional[str]=None
    password: Optional[str]=None
    name: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: Union[int, float] = Field(...)
    email: Optional[str]=None
    password: Optional[str]=None
    name: Optional[str]=None
    role: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    name: str = Field(..., max_length=100)
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetBugsIdQueryParams(BaseModel):
    """Query parameter validation for get_bugs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBugsIdQueryParams(BaseModel):
    """Query parameter validation for delete_bugs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCommentsIdQueryParams(BaseModel):
    """Query parameter validation for get_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCommentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_comments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteActivityLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_activity_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
