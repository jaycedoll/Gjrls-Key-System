# Gjrls Key System

This is a starter Discord + Render + PostgreSQL license-management project.

## Files
- `bot.py`: Discord panel and role-gated buttons.
- `api.py`: key verification API.
- `database.py`: PostgreSQL operations.
- `loader.lua`: executor-side example loader with a key-entry GUI.
- `render.yaml`: Render Blueprint for a Web Service and Background Worker.

## Before deploying
1. Create a Render PostgreSQL database.
2. Create a Render Web Service for `api.py` and a Background Worker for `bot.py`.
3. Set `DATABASE_URL` on both services to the database's **Internal Database URL**.
4. Set `DISCORD_TOKEN`, `GUILD_ID`, `ADMIN_ROLE_ID`, and `LOADER_URL` on the bot worker.
5. Set `API_URL` inside `loader.lua` to the deployed API URL.
6. Upload `loader.lua` to the GitHub location configured by `LOADER_URL`.

## Discord
- `/panel` posts the panel. The configured admin role can post it.
- `Get Key`, `Reset HWID Key`, and `Get Loader` require role ID `1579629452101550260`.
- `/revoke` requires `ADMIN_ROLE_ID`.

## Important security limitations
- The loader's device ID is a client-provided installation identifier, not a true HWID. Executor environments may not offer a stable, trustworthy hardware identifier, and client identifiers can be changed or spoofed.
- A public GitHub raw script URL can be copied and fetched without using the loader. Obfuscation does not prevent that. Do not put secrets in Lua.
- For stronger source protection, serve script content from a private authenticated API endpoint after verification, rather than a public raw URL.
- This is a starter implementation. Add rate limiting, audit logs, expiry/admin management, and abuse monitoring before distributing it widely.
- Never commit Discord tokens, database URLs, or API secrets to GitHub.
