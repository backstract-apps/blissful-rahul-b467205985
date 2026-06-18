from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DailyWords(BaseModel):
    word: str
    game_date_dt: Any
    created_at_dt: Optional[Any]=None


class ReadDailyWords(BaseModel):
    word: str
    game_date_dt: Any
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GameSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    daily_word_id: Optional[Union[int, float]]=None
    guesses: Optional[str]=None
    result: Optional[str]=None
    attempts_used: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadGameSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    daily_word_id: Optional[Union[int, float]]=None
    guesses: Optional[str]=None
    result: Optional[str]=None
    attempts_used: Optional[Union[int, float]]=None
    completed_at_dt: Optional[Any]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class LeaderboardEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    rank_by_streak: Optional[Union[int, float]]=None
    rank_by_wins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    last_updated_dt: Optional[Any]=None


class ReadLeaderboardEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    rank_by_streak: Optional[Union[int, float]]=None
    rank_by_wins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    last_updated_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    best_streak: Optional[Union[int, float]]=None
    total_games_played: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    best_streak: Optional[Union[int, float]]=None
    total_games_played: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostGameSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    daily_word_id: Optional[Union[int, float]]=None
    guesses: Optional[str]=None
    result: Optional[str]=None
    attempts_used: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGameSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    daily_word_id: Optional[Union[int, float]]=None
    guesses: Optional[str]=None
    result: Optional[str]=None
    attempts_used: Optional[Union[int, float]]=None
    completed_at_dt: Optional[str]=None
    share_token: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostLeaderboardEntries(BaseModel):
    user_id: Optional[Union[int, float]]=None
    rank_by_streak: Optional[Union[int, float]]=None
    rank_by_wins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutLeaderboardEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    rank_by_streak: Optional[Union[int, float]]=None
    rank_by_wins: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    last_updated_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDailyWords(BaseModel):
    word: str = Field(..., max_length=5)
    game_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDailyWordsId(BaseModel):
    id: str = Field(..., max_length=100)
    word: str = Field(..., max_length=5)
    game_date_dt: str = Field(..., max_length=100)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerStats(BaseModel):
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    best_streak: Optional[Union[int, float]]=None
    total_games_played: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerStatsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    current_streak: Optional[Union[int, float]]=None
    best_streak: Optional[Union[int, float]]=None
    total_games_played: Optional[Union[int, float]]=None
    total_games_won: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGameSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_game_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_leaderboard_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLeaderboardEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_leaderboard_entries_id"""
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


class GetDailyWordsIdQueryParams(BaseModel):
    """Query parameter validation for get_daily_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDailyWordsIdQueryParams(BaseModel):
    """Query parameter validation for delete_daily_words_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerStatsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerStatsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_stats_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
