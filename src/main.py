import time
import platform
import json
import os
import logging
from datetime import datetime

# Setup logging - ensures logs folder exists
log_dir = '../logs'
if not os.path.exists(log_dir):
    os.makedirs(log_dir)

logging.basicConfig(
    filename=os.path.join(log_dir, 'blocker.log'),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class WebsiteBlocker:
    def __init__(self):
        # Determine hosts path based on OS [cite: 295-298]
        if platform.system() == "Windows":
            self.hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        else:
            self.hosts_path = "/etc/hosts"
        
        self.load_config()

    def load_config(self):
        config_path = '../config/settings.json'
        with open(config_path, 'r') as f:
            config = json.load(f)
            self.blocked_sites = config['blocked_websites']
            self.start_time = datetime.strptime(config['start_time'], "%H:%M:%S").time()
            self.end_time = datetime.strptime(config['end_time'], "%H:%M:%S").time()
            self.redirect = config['redirect_ip']

    def block(self):
        logging.info("Blocking cycle initiated.")
        with open(self.hosts_path, 'r+') as file:
            content = file.read()
            for site in self.blocked_sites:
                if site not in content:
                    file.write(f"{self.redirect} {site}\n")
                    print(f"Blocked: {site}")
                    logging.info(f"Successfully blocked {site}")

    def unblock(self):
        logging.info("Unblocking cycle initiated.")
        with open(self.hosts_path, 'r+') as file:
            lines = file.readlines()
            file.seek(0)
            for line in lines:
                if not any(site in line for site in self.blocked_sites):
                    file.write(line)
            file.truncate()
        print("Websites unblocked.")
        logging.info("All websites unblocked successfully.")

    def run(self):
        while True:
            current_time = datetime.now().time()
            if self.start_time <= current_time <= self.end_time:
                self.block()
            else:
                self.unblock()
            time.sleep(60)

if __name__ == "__main__":
    blocker = WebsiteBlocker()
    print("Website Blocker Service Started...")
    blocker.run()