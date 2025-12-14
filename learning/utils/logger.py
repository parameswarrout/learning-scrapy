import sys
import os
import datetime

def configure_dynamic_logging():
    """
    Parses sys.argv to detect the spider name and returns a path for the log file.
    Creates necessary directories if they don't exist.
    """
    if "crawl" in sys.argv:
        try:
            spider_name_index = sys.argv.index("crawl") + 1
            if spider_name_index < len(sys.argv):
                spider_name = sys.argv[spider_name_index]
                
                # Create log directory structure
                log_dir = os.path.join("log", spider_name)
                if not os.path.exists(log_dir):
                    os.makedirs(log_dir)
                
                # Set Log File with Timestamp
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
                return os.path.join(log_dir, f"{timestamp}.log")
        except Exception as e:
            print(f"Error configuring logging: {e}")
    
    return None
