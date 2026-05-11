from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse
import models, schemas
import boto3
import jwt
from datetime import datetime
import requests
import math
import os
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


async def get_bugs(request: Request, db: Session):

    query = db.query(models.Bugs)

    bugs_all = query.all()
    bugs_all = [new_data.to_dict() for new_data in bugs_all] if bugs_all else bugs_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bugs_all": bugs_all},
    }
    return res


async def get_bugs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Bugs)
    query = query.filter(and_(models.Bugs.id == id))

    bugs_one = query.first()

    bugs_one = (
        (bugs_one.to_dict() if hasattr(bugs_one, "to_dict") else vars(bugs_one))
        if bugs_one
        else bugs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bugs_one": bugs_one},
    }
    return res


async def post_bugs(
    request: Request,
    db: Session,
    raw_data: schemas.PostBugs,
):
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    assignee_id: Union[int, float] = raw_data.assignee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "assignee_id": assignee_id,
        "description": description,
        "created_at_dt": created_at_dt,
    }
    new_bugs = models.Bugs(**record_to_be_added)
    db.add(new_bugs)
    db.commit()
    db.refresh(new_bugs)
    bugs_inserted_record = new_bugs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bugs_inserted_record": bugs_inserted_record},
    }
    return res


async def put_bugs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBugsId,
):
    id: Union[int, float] = raw_data.id
    title: str = raw_data.title
    description: str = raw_data.description
    status: str = raw_data.status
    assignee_id: Union[int, float] = raw_data.assignee_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Bugs)
    query = query.filter(and_(models.Bugs.id == id))
    bugs_edited_record = query.first()

    if bugs_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "assignee_id": assignee_id,
            "description": description,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(bugs_edited_record, key, value)

        db.commit()

        db.refresh(bugs_edited_record)

        bugs_edited_record = (
            bugs_edited_record.to_dict()
            if hasattr(bugs_edited_record, "to_dict")
            else vars(bugs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bugs_edited_record": bugs_edited_record},
    }
    return res


async def delete_bugs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Bugs)
    query = query.filter(and_(models.Bugs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        bugs_deleted = record_to_delete.to_dict()
    else:
        bugs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"bugs_deleted": bugs_deleted},
    }
    return res


async def get_comments(request: Request, db: Session):

    query = db.query(models.Comments)

    comments_all = query.all()
    comments_all = (
        [new_data.to_dict() for new_data in comments_all]
        if comments_all
        else comments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_all": comments_all},
    }
    return res


async def get_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    comments_one = query.first()

    comments_one = (
        (
            comments_one.to_dict()
            if hasattr(comments_one, "to_dict")
            else vars(comments_one)
        )
        if comments_one
        else comments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_one": comments_one},
    }
    return res


async def post_comments(
    request: Request,
    db: Session,
    raw_data: schemas.PostComments,
):
    bug_id: Union[int, float] = raw_data.bug_id
    author_id: Union[int, float] = raw_data.author_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "body": body,
        "bug_id": bug_id,
        "author_id": author_id,
        "created_at_dt": created_at_dt,
    }
    new_comments = models.Comments(**record_to_be_added)
    db.add(new_comments)
    db.commit()
    db.refresh(new_comments)
    comments_inserted_record = new_comments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_inserted_record": comments_inserted_record},
    }
    return res


async def put_comments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCommentsId,
):
    id: Union[int, float] = raw_data.id
    bug_id: Union[int, float] = raw_data.bug_id
    author_id: Union[int, float] = raw_data.author_id
    body: str = raw_data.body
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))
    comments_edited_record = query.first()

    if comments_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "bug_id": bug_id,
            "author_id": author_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(comments_edited_record, key, value)

        db.commit()

        db.refresh(comments_edited_record)

        comments_edited_record = (
            comments_edited_record.to_dict()
            if hasattr(comments_edited_record, "to_dict")
            else vars(comments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_edited_record": comments_edited_record},
    }
    return res


async def get_activity_logs(request: Request, db: Session):

    query = db.query(models.ActivityLogs)

    activity_logs_all = query.all()
    activity_logs_all = (
        [new_data.to_dict() for new_data in activity_logs_all]
        if activity_logs_all
        else activity_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_logs_all": activity_logs_all},
    }
    return res


async def get_activity_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.ActivityLogs)
    query = query.filter(and_(models.ActivityLogs.id == id))

    activity_logs_one = query.first()

    activity_logs_one = (
        (
            activity_logs_one.to_dict()
            if hasattr(activity_logs_one, "to_dict")
            else vars(activity_logs_one)
        )
        if activity_logs_one
        else activity_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_logs_one": activity_logs_one},
    }
    return res


async def post_activity_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostActivityLogs,
):
    bug_id: Union[int, float] = raw_data.bug_id
    actor_id: Union[int, float] = raw_data.actor_id
    action: str = raw_data.action
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "action": action,
        "bug_id": bug_id,
        "actor_id": actor_id,
        "created_at_dt": created_at_dt,
    }
    new_activity_logs = models.ActivityLogs(**record_to_be_added)
    db.add(new_activity_logs)
    db.commit()
    db.refresh(new_activity_logs)
    activity_logs_inserted_record = new_activity_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_logs_inserted_record": activity_logs_inserted_record},
    }
    return res


async def put_activity_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutActivityLogsId,
):
    id: Union[int, float] = raw_data.id
    bug_id: Union[int, float] = raw_data.bug_id
    actor_id: Union[int, float] = raw_data.actor_id
    action: str = raw_data.action
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ActivityLogs)
    query = query.filter(and_(models.ActivityLogs.id == id))
    activity_logs_edited_record = query.first()

    if activity_logs_edited_record:
        for key, value in {
            "id": id,
            "action": action,
            "bug_id": bug_id,
            "actor_id": actor_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(activity_logs_edited_record, key, value)

        db.commit()

        db.refresh(activity_logs_edited_record)

        activity_logs_edited_record = (
            activity_logs_edited_record.to_dict()
            if hasattr(activity_logs_edited_record, "to_dict")
            else vars(activity_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_logs_edited_record": activity_logs_edited_record},
    }
    return res


async def get_users(request: Request, db: Session):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    name: str = raw_data.name
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "role": role,
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: Union[int, float] = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    name: str = raw_data.name
    role: str = raw_data.role
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "role": role,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def delete_comments_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.Comments)
    query = query.filter(and_(models.Comments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        comments_deleted = record_to_delete.to_dict()
    else:
        comments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"comments_deleted": comments_deleted},
    }
    return res


async def delete_activity_logs_id(request: Request, db: Session, id: Union[int, float]):

    query = db.query(models.ActivityLogs)
    query = query.filter(and_(models.ActivityLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        activity_logs_deleted = record_to_delete.to_dict()
    else:
        activity_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"activity_logs_deleted": activity_logs_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request, db: Session
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YUBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiMWIzZGE5MTY3Y2YzNGRkYzlhYWU1ZGExMzViNjQxYTIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2hpdmFtMTEyMzQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3NzkwODk1MDcsICJleHBpcnlfdGltZSI6IDE3NzkwODk1MDd9FLnAiNGEnqpOVY3IgV6s1iS1pRXD3ZOdEWuSpFb1jKFPzO5q0Jhunab_Lumkf4KAo0mLVor37fysRE6_bxHTAA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_04d5f84cb7e34897bb4fd72a8c7dfe83",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    name: str = raw_data.name
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"name": name, "email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """SmK4TqbSOZ4WzabUl3nl2rFqgem2ukG_KiGdkIU1k6Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request, db: Session
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """SmK4TqbSOZ4WzabUl3nl2rFqgem2ukG_KiGdkIU1k6Y="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(request: Request, db: Session):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """SmK4TqbSOZ4WzabUl3nl2rFqgem2ukG_KiGdkIU1k6Y=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res
