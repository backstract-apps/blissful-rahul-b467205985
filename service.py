from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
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


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_game_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.GameSessions)

    game_sessions_all = query.all()
    game_sessions_all = (
        [new_data.to_dict() for new_data in game_sessions_all]
        if game_sessions_all
        else game_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_all": game_sessions_all},
    }
    return res


async def get_leaderboard_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.LeaderboardEntries)

    leaderboard_entries_all = query.all()
    leaderboard_entries_all = (
        [new_data.to_dict() for new_data in leaderboard_entries_all]
        if leaderboard_entries_all
        else leaderboard_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_all": leaderboard_entries_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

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


async def get_daily_words(
    request: Request,
    db: Session,
):

    query = db.query(models.DailyWords)

    daily_words_all = query.all()
    daily_words_all = (
        [new_data.to_dict() for new_data in daily_words_all]
        if daily_words_all
        else daily_words_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_words_all": daily_words_all},
    }
    return res


async def get_player_stats(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerStats)

    player_stats_all = query.all()
    player_stats_all = (
        [new_data.to_dict() for new_data in player_stats_all]
        if player_stats_all
        else player_stats_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_stats_all": player_stats_all},
    }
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

    secret_key = """ULTAePSROMXB1WAbpix26igKJOgU_YStjjO7cPCN3WQ="""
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


async def get_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    game_sessions_one = query.first()

    game_sessions_one = (
        (
            game_sessions_one.to_dict()
            if hasattr(game_sessions_one, "to_dict")
            else vars(game_sessions_one)
        )
        if game_sessions_one
        else game_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_one": game_sessions_one},
    }
    return res


async def post_game_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGameSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    daily_word_id: Union[int, float] = raw_data.daily_word_id
    guesses: str = raw_data.guesses
    result: str = raw_data.result
    attempts_used: Union[int, float] = raw_data.attempts_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "result": result,
        "guesses": guesses,
        "user_id": user_id,
        "share_token": share_token,
        "attempts_used": attempts_used,
        "created_at_dt": created_at_dt,
        "daily_word_id": daily_word_id,
        "updated_at_dt": updated_at_dt,
        "completed_at_dt": completed_at_dt,
    }
    new_game_sessions = models.GameSessions(**record_to_be_added)
    db.add(new_game_sessions)
    db.commit()
    db.refresh(new_game_sessions)
    game_sessions_inserted_record = new_game_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_inserted_record": game_sessions_inserted_record},
    }
    return res


async def put_game_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGameSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    daily_word_id: Union[int, float] = raw_data.daily_word_id
    guesses: str = raw_data.guesses
    result: str = raw_data.result
    attempts_used: Union[int, float] = raw_data.attempts_used
    completed_at_dt: str = convert_to_datetime(raw_data.completed_at_dt)
    share_token: str = raw_data.share_token
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))
    game_sessions_edited_record = query.first()

    if game_sessions_edited_record:
        for key, value in {
            "id": id,
            "result": result,
            "guesses": guesses,
            "user_id": user_id,
            "share_token": share_token,
            "attempts_used": attempts_used,
            "created_at_dt": created_at_dt,
            "daily_word_id": daily_word_id,
            "updated_at_dt": updated_at_dt,
            "completed_at_dt": completed_at_dt,
        }.items():
            setattr(game_sessions_edited_record, key, value)

        db.commit()

        db.refresh(game_sessions_edited_record)

        game_sessions_edited_record = (
            game_sessions_edited_record.to_dict()
            if hasattr(game_sessions_edited_record, "to_dict")
            else vars(game_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_edited_record": game_sessions_edited_record},
    }
    return res


async def delete_game_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GameSessions)
    query = query.filter(and_(models.GameSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        game_sessions_deleted = record_to_delete.to_dict()
    else:
        game_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"game_sessions_deleted": game_sessions_deleted},
    }
    return res


async def get_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    leaderboard_entries_one = query.first()

    leaderboard_entries_one = (
        (
            leaderboard_entries_one.to_dict()
            if hasattr(leaderboard_entries_one, "to_dict")
            else vars(leaderboard_entries_one)
        )
        if leaderboard_entries_one
        else leaderboard_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_one": leaderboard_entries_one},
    }
    return res


async def post_leaderboard_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostLeaderboardEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    rank_by_streak: Union[int, float] = raw_data.rank_by_streak
    rank_by_wins: Union[int, float] = raw_data.rank_by_wins
    current_streak: Union[int, float] = raw_data.current_streak
    total_games_won: Union[int, float] = raw_data.total_games_won
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    record_to_be_added = {
        "user_id": user_id,
        "rank_by_wins": rank_by_wins,
        "current_streak": current_streak,
        "rank_by_streak": rank_by_streak,
        "last_updated_dt": last_updated_dt,
        "total_games_won": total_games_won,
    }
    new_leaderboard_entries = models.LeaderboardEntries(**record_to_be_added)
    db.add(new_leaderboard_entries)
    db.commit()
    db.refresh(new_leaderboard_entries)
    leaderboard_entries_inserted_record = new_leaderboard_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_inserted_record": leaderboard_entries_inserted_record
        },
    }
    return res


async def put_leaderboard_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLeaderboardEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    rank_by_streak: Union[int, float] = raw_data.rank_by_streak
    rank_by_wins: Union[int, float] = raw_data.rank_by_wins
    current_streak: Union[int, float] = raw_data.current_streak
    total_games_won: Union[int, float] = raw_data.total_games_won
    last_updated_dt: str = convert_to_datetime(raw_data.last_updated_dt)

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))
    leaderboard_entries_edited_record = query.first()

    if leaderboard_entries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "rank_by_wins": rank_by_wins,
            "current_streak": current_streak,
            "rank_by_streak": rank_by_streak,
            "last_updated_dt": last_updated_dt,
            "total_games_won": total_games_won,
        }.items():
            setattr(leaderboard_entries_edited_record, key, value)

        db.commit()

        db.refresh(leaderboard_entries_edited_record)

        leaderboard_entries_edited_record = (
            leaderboard_entries_edited_record.to_dict()
            if hasattr(leaderboard_entries_edited_record, "to_dict")
            else vars(leaderboard_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "leaderboard_entries_edited_record": leaderboard_entries_edited_record
        },
    }
    return res


async def delete_leaderboard_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LeaderboardEntries)
    query = query.filter(and_(models.LeaderboardEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        leaderboard_entries_deleted = record_to_delete.to_dict()
    else:
        leaderboard_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"leaderboard_entries_deleted": leaderboard_entries_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpKzkwOEBtYXlzb24uZGV2IiwgInVzZXJfaWQiOiAiY2RiMWZlM2Y5N2M1NDZlODg3ZjdlMTZhMGRhMTdmMzIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiY2RiMWZlM2Y5N2M1NDZlODg3ZjdlMTZhMGRhMTdmMzIiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIzODk1OTcsICJleHBpcnlfdGltZSI6IDE3ODIzODk1OTd9cQ6riaAwFfpEe3nANIgT8xx08rnIdvpYXLTrwNthyO0V-8-Y6lWsNqsPRnWJfi6cUD6tqjVXKsL8nWXlL1XrBQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_247105c2940d408cb4f49dd3cb6480ec",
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


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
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

    secret_key = """ULTAePSROMXB1WAbpix26igKJOgU_YStjjO7cPCN3WQ="""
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


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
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
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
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


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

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


async def get_daily_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyWords)
    query = query.filter(and_(models.DailyWords.id == id))

    daily_words_one = query.first()

    daily_words_one = (
        (
            daily_words_one.to_dict()
            if hasattr(daily_words_one, "to_dict")
            else vars(daily_words_one)
        )
        if daily_words_one
        else daily_words_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_words_one": daily_words_one},
    }
    return res


async def post_daily_words(
    request: Request,
    db: Session,
    raw_data: schemas.PostDailyWords,
):
    word: str = raw_data.word
    game_date_dt: str = convert_to_datetime(raw_data.game_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "word": word,
        "game_date_dt": game_date_dt,
        "created_at_dt": created_at_dt,
    }
    new_daily_words = models.DailyWords(**record_to_be_added)
    db.add(new_daily_words)
    db.commit()
    db.refresh(new_daily_words)
    daily_words_inserted_record = new_daily_words.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_words_inserted_record": daily_words_inserted_record},
    }
    return res


async def put_daily_words_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDailyWordsId,
):
    id: str = raw_data.id
    word: str = raw_data.word
    game_date_dt: str = convert_to_datetime(raw_data.game_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DailyWords)
    query = query.filter(and_(models.DailyWords.id == id))
    daily_words_edited_record = query.first()

    if daily_words_edited_record:
        for key, value in {
            "id": id,
            "word": word,
            "game_date_dt": game_date_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(daily_words_edited_record, key, value)

        db.commit()

        db.refresh(daily_words_edited_record)

        daily_words_edited_record = (
            daily_words_edited_record.to_dict()
            if hasattr(daily_words_edited_record, "to_dict")
            else vars(daily_words_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_words_edited_record": daily_words_edited_record},
    }
    return res


async def delete_daily_words_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DailyWords)
    query = query.filter(and_(models.DailyWords.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        daily_words_deleted = record_to_delete.to_dict()
    else:
        daily_words_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"daily_words_deleted": daily_words_deleted},
    }
    return res


async def get_player_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStats)
    query = query.filter(and_(models.PlayerStats.id == id))

    player_stats_one = query.first()

    player_stats_one = (
        (
            player_stats_one.to_dict()
            if hasattr(player_stats_one, "to_dict")
            else vars(player_stats_one)
        )
        if player_stats_one
        else player_stats_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_stats_one": player_stats_one},
    }
    return res


async def post_player_stats(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerStats,
):
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    best_streak: Union[int, float] = raw_data.best_streak
    total_games_played: Union[int, float] = raw_data.total_games_played
    total_games_won: Union[int, float] = raw_data.total_games_won
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "best_streak": best_streak,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "current_streak": current_streak,
        "total_games_won": total_games_won,
        "total_games_played": total_games_played,
    }
    new_player_stats = models.PlayerStats(**record_to_be_added)
    db.add(new_player_stats)
    db.commit()
    db.refresh(new_player_stats)
    player_stats_inserted_record = new_player_stats.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_stats_inserted_record": player_stats_inserted_record},
    }
    return res


async def put_player_stats_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerStatsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    current_streak: Union[int, float] = raw_data.current_streak
    best_streak: Union[int, float] = raw_data.best_streak
    total_games_played: Union[int, float] = raw_data.total_games_played
    total_games_won: Union[int, float] = raw_data.total_games_won
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerStats)
    query = query.filter(and_(models.PlayerStats.id == id))
    player_stats_edited_record = query.first()

    if player_stats_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "best_streak": best_streak,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "current_streak": current_streak,
            "total_games_won": total_games_won,
            "total_games_played": total_games_played,
        }.items():
            setattr(player_stats_edited_record, key, value)

        db.commit()

        db.refresh(player_stats_edited_record)

        player_stats_edited_record = (
            player_stats_edited_record.to_dict()
            if hasattr(player_stats_edited_record, "to_dict")
            else vars(player_stats_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_stats_edited_record": player_stats_edited_record},
    }
    return res


async def delete_player_stats_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerStats)
    query = query.filter(and_(models.PlayerStats.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_stats_deleted = record_to_delete.to_dict()
    else:
        player_stats_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_stats_deleted": player_stats_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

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
            """ULTAePSROMXB1WAbpix26igKJOgU_YStjjO7cPCN3WQ=""",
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


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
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

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
