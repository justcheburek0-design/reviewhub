"""Entry point for ReviewHub backend."""
import uvicorn


def main():
    """Run the ReviewHub application."""
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        workers=4,
        log_level="info",
        access_log=True,
    )


if __name__ == "__main__":
    main()
