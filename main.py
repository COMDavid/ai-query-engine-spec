"""
Auto Data Platform - Main Entry Point
"""
import sys
import argparse

from src.api import run_api_server
from scripts.initialize import initialize_platform
from scripts.example_usage import example_workflow
from scripts.test_basic import test_lance_schemas, test_lance_table_manager


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Auto Data Platform")
    parser.add_argument(
        "command",
        choices=["init", "api", "example", "test"],
        help="Command to run"
    )
    parser.add_argument("--host", default="0.0.0.0", help="API server host")
    parser.add_argument("--port", type=int, default=8000, help="API server port")
    
    args = parser.parse_args()
    
    if args.command == "init":
        print("Initializing platform...")
        initialize_platform()
        
    elif args.command == "api":
        print(f"Starting API server on {args.host}:{args.port}...")
        run_api_server(args.host, args.port)
        
    elif args.command == "example":
        print("Running example workflow...")
        example_workflow()
        
    elif args.command == "test":
        print("Running basic tests...")
        test_lance_schemas()
        test_lance_table_manager()
        print("Tests completed")


if __name__ == "__main__":
    main()