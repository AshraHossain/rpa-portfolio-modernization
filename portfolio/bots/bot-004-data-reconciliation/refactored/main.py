"""BOT-004 Data Reconciliation — entrypoint."""
import datetime
import uvicorn
from bot_004.config import Bot004Config
from bot_004.runner import run
from shared.bot_server import create_app

_config = Bot004Config()

def _today_range() -> dict:
    today = datetime.date.today()
    first_of_month = today.replace(day=1)
    return {
        "config": _config,
        "date_from": first_of_month.isoformat(),
        "date_to": today.isoformat(),
    }

app = create_app(
    bot_id="BOT-004",
    version="2.0.0",
    run_func=run,
    run_kwargs_factory=_today_range,
)

if __name__ == "__main__":
    uvicorn.run("bot_004.main:app", host="0.0.0.0", port=_config.metrics_port, reload=False)
