#!/usr/bin/env python3
"""
Entry point for PaaS deployment (app.py).
Runs the Telegram bot with health check server.
"""
from bot.main import main

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())