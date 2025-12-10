from fastapi import FastAPI, HTTPException, Query
from typing import Optional
import os
from log_parser import LogParser

app = FastAPI(
    title="Read Log File API",
    description="REST API for accessing and analyzing log file data",
    version="1.0.0"
)

LOG_DIRECTORY = os.getenv("LOG_DIRECTORY", "./logs")
log_parser = LogParser(LOG_DIRECTORY)

try:
    log_parser.parse_log_files()
    print(f"Loaded {len(log_parser.logs)} log entries from {LOG_DIRECTORY}")
except Exception as e:
    print(f"Warning: Couldn't load log files: {e}")


@app.get("/")
def root():
    return {
        "message": "Welcome to Read Log File API!",
        "available_endpoints": {
            "GET /logs": "Get all log entries (with optional filters)",
            "GET /logs/stats": "Get statistics about the logs",
            "GET /logs/{log_id}": "Get a specific log by its ID"
        }
    }


@app.get("/logs")

def get_logs(
    level = None,
    component = None,
    start_time = None,
    end_time = None,
    limit: int = Query(10, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    try:
        logs = log_parser.get_all_logs(level, component, start_time, end_time)
        paginated_logs = logs[offset : offset + limit]
        
        return {
            "all_total": len(logs),
            "total": len(paginated_logs),
            "limit": limit,
            "offset": offset,
            "filters": {
                "level": level,
                "component": component,
                "start_time": start_time,
                "end_time": end_time
            },
            "logs": paginated_logs
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid query parameter: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/logs/stats")
def get_logs_stats():
    try:
        stats = log_parser.get_statistics()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Something went wrong: {str(e)}")


@app.get("/logs/{log_id}")
def get_log_by_id(log_id):
    try:
        log = log_parser.get_log_by_id(log_id)
        if log is None:
            raise HTTPException(status_code=404, detail=f"No log found with ID '{log_id}'")
        return log
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Something went wrong: {str(e)}")


@app.post("/reload")
def reload_logs():
    try:
        log_parser.parse_log_files()
        return {
            "message": "Logs reloaded!",
            "total_entries": len(log_parser.logs)
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reloading: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    print("Starting server on http://localhost:8000")
    uvicorn.run(app, host="0.0.0.0", port=8000)
