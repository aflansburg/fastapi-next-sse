import argparse
from config import AppConfig, get_logger

log = get_logger("api").bind(name="api")


def start_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    import uvicorn

    log.info("Starting FastAPI server", host=host, port=port, reload=reload)

    uvicorn.run(
        "server:app",
        host=host,
        port=port,
        reload=reload,
        timeout_keep_alive=30,
        timeout_graceful_shutdown=30,
    )


def main():
    """Main application entry point."""
    app_config = AppConfig()

    log.info("Starting the api!")
    log.info("Configuration:", **app_config.get_config_dict(mask_sensitive=True))

    # Parse command line arguments
    parser = argparse.ArgumentParser(description="API")
    parser.add_argument("--server", action="store_true", help="Start FastAPI server")
    parser.add_argument("--host", default="0.0.0.0", help="Server host")
    parser.add_argument("--port", type=int, default=app_config.PORT, help="Server port")
    parser.add_argument(
        "--reload", action="store_true", help="Enable auto-reload (development)"
    )

    args = parser.parse_args()

    if args.server:
        start_server(host=args.host, port=args.port, reload=args.reload)
    else:
        log.info("App initialized successfully. Use --server to start web server.")


if __name__ == "__main__":
    main()
