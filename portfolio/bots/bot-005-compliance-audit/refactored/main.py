"""BOT-005 Compliance Auditor — entrypoint."""
import uvicorn
from bot_005.config import Bot005Config
from bot_005.runner import run
from shared.bot_server import create_app

_config = Bot005Config()

app = create_app(
    bot_id="BOT-005",
    version="2.0.0",
    run_func=run,
    run_kwargs_factory=lambda: {"config": _config},
)

if __name__ == "__main__":
    uvicorn.run("bot_005.main:app", host="0.0.0.0", port=_config.metrics_port, reload=False)
