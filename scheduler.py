#!/usr/bin/env python3
"""
scheduler.py - Makes this a truly automated agent
Run: python scheduler.py (runs in background)
"""
import schedule
import time
import subprocess
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

def run_agent():
    """Run the main agent and handle any errors"""
    try:
        logger.info("Starting daily HN digest generation...")
        result = subprocess.run(['python', 'agent.py'], 
                              capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            logger.info("✅ Digest generated successfully")
        else:
            logger.error(f"❌ Agent failed: {result.stderr}")
    except subprocess.TimeoutExpired:
        logger.error("❌ Agent timed out after 5 minutes")
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}")

def main():
    # Schedule daily at 8 AM
    schedule.every().day.at("08:00").do(run_agent)
    
    # Also allow manual trigger for testing
    schedule.every().minute.do(run_agent).tag('test')
    schedule.clear('test')  # Remove test job immediately
    
    logger.info("🤖 HN Agent scheduler started. Running daily at 8:00 AM")
    logger.info("Press Ctrl+C to stop")
    
    # Run once immediately for demo
    run_agent()
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")

if __name__ == "__main__":
    main()