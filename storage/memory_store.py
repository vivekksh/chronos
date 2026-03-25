# Simple in-memory storage

reconciliation_logs = []
forecast_logs = []
actions_logs = []


def store_reconciliation(data):
    reconciliation_logs.append(data)


def store_forecast(data):
    forecast_logs.append(data)


def store_actions(data):
    actions_logs.append(data)


def get_all_logs():
    return {
        "reconciliation": reconciliation_logs,
        "forecast": forecast_logs,
        "actions": actions_logs
    }