"""log_key_value: a small key-value store that keeps its data in an append-only log."""
import json

class LogKV:
    """Each write is one line of JSON at the end of the log file:

    {"key": "city", "value": "Paris"}
    """

    def __init__(self, path):
        self.path = path

    def set(self, key, value):
        """Save a string value under a string key.

        Add one record to the end of the log. Never change earlier lines.
        """
        with open(self.path,'a') as wb:
            wb.write(json.dumps({'key': key, 'value': value}) + '\n')


    def get(self, key):
        """Return the newest value for key, or None if it was never set.

        For now, read the log from the start. The index comes in exercise 2.
        """
        newest = None
        try:
            with open(self.path,'r') as rb:
                for line in rb:
                    record = json.loads(line)
                    if record['key'] == key:
                        newest = record['value']
        except FileNotFoundError:
            pass
        
        return newest
