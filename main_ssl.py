# Sets the certificate bundle, builds those intents, holds 127.0.0.1:48731, hashes the slash-command tree, and prints background errors, because login needs certificates, member intents, and a lock so a second copy of the bot cannot start on the same machine.

import asyncio
import certifi
import hashlib
import json
import os
import socket
import ssl
import sys

import aiohttp
import discord


_single_instance_socket = None


def safe_asyncio_exception_handler(loop, context):
    """Prints the exception traceback, or the exception type and message when decoding fails, because a failed background task should be printed, including when the traceback cannot be decoded."""
    error, message = context.get('exception'), context.get('message', '')
    if error is None:
        print(message, file=sys.stderr)
        return
    try:
        import traceback
        print(''.join(traceback.format_exception(type(error), error, error.__traceback__)), file=sys.stderr)
    except UnicodeDecodeError:
        print(f'Task exception: {type(error).__name__}: {error}', file=sys.stderr)


def setup_ssl():
    """Points SSL_CERT_FILE at certifi and wraps TCPConnector so new connections use that context, because hTTPS calls need a certificate bundle, and aiohttp has to use that bundle."""
    os.environ['SSL_CERT_FILE'] = os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
    context, original = ssl.create_default_context(cafile=certifi.where()), aiohttp.TCPConnector
    def patched(*args, **kwargs):
        """Sets ssl to the certifi context when the caller left ssl at the default, then builds the original connector, because aiohttp builds its own connector, so the certificate context has to be injected there."""
        kwargs['ssl'] = context if kwargs.get('ssl', True) is True else kwargs['ssl']
        return original(*args, **kwargs)
    aiohttp.TCPConnector = patched


def ensure_single_instance():
    """Binds 127.0.0.1:48731 and returns False when that port is already taken, because two copies of the bot would both post panels and grant xp."""
    global _single_instance_socket
    lock_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        lock_socket.bind(('127.0.0.1', 48731)); lock_socket.listen(1)
        _single_instance_socket = lock_socket
        return True
    except OSError:
        lock_socket.close()
        return False


def build_intents() -> discord.Intents:
    """Returns the default intents with message content and members enabled, because the bot reads message text and member lists, and Discord only sends those when the intents are on."""
    intents = discord.Intents.default()
    intents.message_content = intents.members = True
    return intents


def tree_fingerprint(bot) -> str:
    """Hashes the sorted names and descriptions of every slash command, because slash sync is slow, so it should run only when the command tree actually changed."""
    entries = [{'name': getattr(command, 'qualified_name', None) or getattr(command, 'name', ''), 'description': getattr(command, 'description', '') or ''} for command in bot.tree.walk_commands()]
    return hashlib.sha256(json.dumps(sorted(entries, key=lambda item: item['name']), ensure_ascii=False, sort_keys=True).encode()).hexdigest()
