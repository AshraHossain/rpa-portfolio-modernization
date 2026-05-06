"""BOT-002 Employee Onboarding — entrypoint."""
import datetime
import uvicorn
from bot_002.config import Bot002Config
from bot_002.runner import run
from shared.bot_server import create_app

_config = Bot002Config()

app = create_app(
    bot_id="BOT-002",
    version="2.0.0",
    run_func=run,
    run_kwargs_factory=lambda: {
        "config": _config,
        "target_date": datetime.date.today().isoformat(),
    },
)

if __name__ == "__main__":
    uvicorn.run("bot_002.main:app", host="0.0.0.0", port=_config.metrics_port, reload=False)
