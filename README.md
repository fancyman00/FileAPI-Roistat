# FileAPI-Roistat

## Local configuration

Copy `app/.env.example` to `app/.env`. Configure `ROISTAT_API_KEY`, `METRIKA_OAUTH_KEY`, `ROISTAT_PROJECT`, and `METRIKA_COUNTER` with values for your own accounts. The existing settings class loads `app/.env`; the database and public API defaults are shown in the example file.

Local environment files and private-key files are ignored by Git. The example file intentionally contains no API credentials. Removing `app/.env` from the current branch does not erase earlier commits; replace previously exposed credentials through their providers before reuse.
