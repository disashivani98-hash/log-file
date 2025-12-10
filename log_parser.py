from datetime import datetime
from typing import List, Dict, Optional
from pathlib import Path

class LogEntry:    
    def __init__(self, log_id, timestamp, level, component, message):
        self.log_id = log_id
        self.timestamp = timestamp
        self.level = level
        self.component = component
        self.message = message
    
    def to_dict(self):
        return {
            "log_id": self.log_id,
            "timestamp": self.timestamp,
            "level": self.level,
            "component": self.component,
            "message": self.message
        }
    
    def get_datetime(self):
        return datetime.strptime(self.timestamp, "%Y-%m-%d %H:%M:%S")


class LogParser:    
    def __init__(self, log_directory):
        self.log_directory = Path(log_directory)
        self.logs = []
        self._log_counter = 0
    
    def parse_log_files(self):
        self.logs = []
        self._log_counter = 0
        
        # if directory exists
        if not self.log_directory.exists():
            raise FileNotFoundError(f"Can't find log directory: {self.log_directory}")
        
        # get all .log files
        log_files = list(self.log_directory.glob("*.log"))
        
        if not log_files:
            raise FileNotFoundError(f"No log files found in: {self.log_directory}")
        
        for log_file in log_files:
            print('log_file: --', log_file)
            self._parse_file(log_file)
    
    def _parse_file(self, file_path):
        print('file_path: ', file_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:  
                    continue
                
                print('line: ', line)
                parts = line.split('\t')
                print('parts: ', parts)
                
                if len(parts) == 4:
                    timestamp, level, component, message = parts
                    self._log_counter += 1
                    log_id = f"log_{self._log_counter:06d}"  # log_000001, log_000002.
                    
                    log_entry = LogEntry(log_id, timestamp, level, component, message)
                    self.logs.append(log_entry)
    
    def get_all_logs(self, level=None, component=None, start_time=None, end_time=None):     #filter func()
        filtered_logs = self.logs
        
        if level:
            filtered_logs = [log for log in filtered_logs if log.level == level]
        if component:
            filtered_logs = [log for log in filtered_logs if log.component == component]
        if start_time:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
            filtered_logs = [log for log in filtered_logs if log.get_datetime() >= start_dt]
        if end_time:
            end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            filtered_logs = [log for log in filtered_logs if log.get_datetime() <= end_dt]
        
        return [log.to_dict() for log in filtered_logs]
    
    def get_log_by_id(self, log_id):
        for log in self.logs:
            if log.log_id == log_id:
                return log.to_dict()
        return None 
    
    def get_statistics(self):
        total_entries = len(self.logs)
        
        level_counts = {}
        for log in self.logs:
            if log.level in level_counts:
                level_counts[log.level] += 1
            else:
                level_counts[log.level] = 1
        
        component_counts = {}
        for log in self.logs:
            if log.component in component_counts:
                component_counts[log.component] += 1
            else:
                component_counts[log.component] = 1
        
        return {
            "total_entries": total_entries,
            "counts_by_level": level_counts,
            "counts_by_component": component_counts
        }
