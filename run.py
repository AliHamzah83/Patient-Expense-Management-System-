import sys
import argparse
from multiprocessing import Process

def run_web(debug=True):
    from main import app
    app.run(host='localhost', port=5000, debug=debug)

def run_desktop():
    from desktop_app import main
    main()

def main():
    parser = argparse.ArgumentParser(description='Patient Expense Management System')
    parser.add_argument('--mode', choices=['web', 'desktop', 'both'], default='both',
                      help='Run mode: web, desktop, or both (default: both)')
    
    args = parser.parse_args()
    
    if args.mode == 'web':
        run_web()
    elif args.mode == 'desktop':
        run_desktop()
    else:  # both
        import threading
        
        # Start web server in a thread with debug mode disabled
        web_thread = threading.Thread(target=lambda: run_web(debug=False))
        web_thread.daemon = True  # Thread will be terminated when main program exits
        web_thread.start()
        
        # Run desktop app in main thread
        run_desktop()

if __name__ == '__main__':
    main()