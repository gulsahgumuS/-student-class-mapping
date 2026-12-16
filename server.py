"""Run the Student API server: python server.py [--port 8000]"""

import argparse

from student_system.api import create_demo_service, create_server


def main() -> None:
    parser = argparse.ArgumentParser(description="Student API server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    server = create_server(create_demo_service(), args.host, args.port)
    print(f"Student API running on http://{args.host}:{args.port}/  (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
