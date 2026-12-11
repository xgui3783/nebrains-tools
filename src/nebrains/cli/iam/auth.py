import json
import click
from typing import List
from dataclasses import dataclass
import time
import sys
from functools import wraps
from typing import Callable

from nebrains.iam.device_flow import start as start_device_flow
from nebrains.iam.refresh import smart_refresh
from nebrains.iam.client_credential import ClientCredentialsSession
from nebrains.common import decode_jwt

from ...config import (
    token_path,
    NEBRAINS_TOOLS_AUTH_TOKEN,
    NEBRAINS_TOOLS_CLIENT_ID,
    NEBRAINS_TOOLS_CLIENT_SECRET,
    NEBRAINS_TOOLS_REFRESH_TOKEN,
    NEBRAINS_TOOLS_TOKEN_SCOPE,
)

class TokenDoesNotExistException(Exception): pass


@dataclass
class TokenObj:
    token: str
    exp: int
    scope: List[str]

    def is_expired(self):
        exp_utc_seconds = self.exp
        now_tc_seconds = time.time()
        return now_tc_seconds > exp_utc_seconds
    
    @classmethod
    def from_str(cls, token_str: str):
        _hdr, info = decode_jwt(token_str)
        return cls(
            token=token_str,
            exp=info.get("exp"),
            scope=info.get("scope").split(" "))

def _str_to_token(cache_to_file: bool=False):
    def outer(fn: Callable[[], str]):
        @wraps(fn)
        def inner(*args, **kwargs):
            token_str = fn(*args, **kwargs)
            if not token_str:
                return
            token = TokenObj.from_str(token_str)
            if not token.is_expired():
                if cache_to_file:
                    token_path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
                    token_path.write_text(token_str)
                return token
        return inner
    return outer

@_str_to_token(cache_to_file=True)
def _get_token_refreshed():
    if NEBRAINS_TOOLS_REFRESH_TOKEN and NEBRAINS_TOOLS_CLIENT_ID:
        token, refresh_token, refreshed = smart_refresh(NEBRAINS_TOOLS_REFRESH_TOKEN, NEBRAINS_TOOLS_CLIENT_ID)
        return token

@_str_to_token(cache_to_file=True)
def _get_token_s2s():
    if NEBRAINS_TOOLS_CLIENT_ID and NEBRAINS_TOOLS_CLIENT_SECRET:
        sess = ClientCredentialsSession(NEBRAINS_TOOLS_CLIENT_ID, NEBRAINS_TOOLS_CLIENT_SECRET, scope=NEBRAINS_TOOLS_TOKEN_SCOPE.split(" ") or [])
        token = sess.get_token()
        return token

@_str_to_token()
def _get_token_from_file():
    if token_path.exists():
        
        with open(token_path, "r") as fp:
            return fp.read()

@_str_to_token()
def _get_token_from_env():
    if NEBRAINS_TOOLS_AUTH_TOKEN:
        return NEBRAINS_TOOLS_AUTH_TOKEN

# Token resolution order. NEBRAINS_TOOLS_AUTH_TOKEN takes precedence; each
# provider yields a non-expired token or None. Reorder deliberately.
_RESOLUTION_CHAIN = (
    _get_token_from_env,
    _get_token_from_file,
    _get_token_s2s,
    _get_token_refreshed,
)

def get_current_token() -> TokenObj:
    for provider in _RESOLUTION_CHAIN:
        if token := provider():
            return token

    raise TokenDoesNotExistException

def delete_curr_token():
    if token_path.exists():
        token_path.unlink()
    

@click.group()
def auth():
    """Everthing auth related (login/logout, print/debug/set token)"""
    pass

@click.command()
@click.argument("token", required=True, type=str)
def set_token(token: str):
    """Set token"""
    token_path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    token_path.write_text(token)

auth.add_command(set_token, "set-token")

@click.command()
@click.option("--scope", help="Comma separated additional scopes to ask for. e.g. profile,group,team,email")
@click.option("--force", "-f", help="Do not check existing token.", is_flag=True)
@click.option("--print", "printflag", help="Print token to stdout. Will not save. (Useful for one time generation of token)", is_flag=True)
@click.option("--client-id", help="client-id for client credential flow")
@click.option("--client-secret", help="client-secret for client credential flow")
def login(scope:str, force: bool, printflag: bool, client_id: str, client_secret: str):
    """Login (via siibra)
    
    if --client-id is provided, will overwrite the default client-id (siibra)
    if --client-secret is provided, will use client credential flow
    otherwise will use device flow."""
    parsed_scopes=[scope for scope in (scope or "").split(",") if scope]
    if not force:
        try:
            token_inst = get_current_token()
            token_expired_flag = token_inst.is_expired()
            
            if token_expired_flag:
                raise TokenDoesNotExistException
            
            not_included_scope = [s for s in parsed_scopes if (s not in token_inst.scope)]
            if len(not_included_scope) == 0:
                print("Current token can be reused.")
                return
            print(f"Requested scopes {not_included_scope} is not in the current token's scopes {token_inst.scope}. Rerequesting...")

        except TokenDoesNotExistException:
            pass

    token_path.parent.mkdir(exist_ok=True, parents=True, mode=0o700)
    if client_id and client_secret:
        sess = ClientCredentialsSession(client_id, client_secret, scope=parsed_scopes)
        token = sess.get_token()
    else:
        token = start_device_flow(scope=parsed_scopes, client_id=client_id)

    if printflag:
        print(token)
        return
    token_path.write_text(token)    
    print("Auth successful!", file=sys.stderr)

auth.add_command(login, "login")

@click.command()
def logout():
    """Logout"""
    delete_curr_token()

auth.add_command(logout, "logout")

@click.command()
@click.option("--ignore-expiry", "-i", help="Do not try to check expiry.", is_flag=True)
@click.option("--decode", help="Decode jwt", is_flag=True)
def _print(ignore_expiry, decode):
    """Print token"""
    try:
        token = get_current_token()
        if not ignore_expiry:
            if token.is_expired():
                print("Token expired", file=sys.stderr)
                sys.exit(1)
        if decode:
            hdr_json, info_json = decode_jwt(token.token)
            sig = token.token.split(".")[2]
            print(json.dumps(hdr_json, indent=2))
            print("=====")
            print(json.dumps(info_json, indent=2))
            print("=====")
            print(sig)
            return
        print(token.token)
    except TokenDoesNotExistException:
        print("Token not found.", file=sys.stderr)
        sys.exit(1)

auth.add_command(_print, "print")

__all__ = [
    "start_device_flow",
    "ClientCredentialsSession",
    "auth",
    "decode_jwt",
    "get_current_token",
    "TokenDoesNotExistException"
]
