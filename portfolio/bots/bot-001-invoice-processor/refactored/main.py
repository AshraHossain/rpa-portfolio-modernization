"""BOT-001 Invoice Processor — entrypoint."""
import uvicorn
from bot_001.config import Bot001Config
from bot_001.runner import run
from shared.bot_server import create_app

_config = Bot001Config()

app = create_app(
    bot_id="BOT-001",
    version="2.0.0",
    run_func=run,
    run_kwargs_factory=lambda: {"config": _config},
)

if __name__ == "__main__":
    uvicorn.run("bot_001.main:app", host="0.0.0.0", port=_config.metrics_port, reload=False)
