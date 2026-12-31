"""log_key_value: a small key-value store that keeps its data in an append-only log."""
import json

class LogKV:
    """Each write is one line of JSON at the end of the log file:

    {"key": "city", "value": "Paris"}

    self.index maps each key to the byte where its newest line starts.
    """

    def __init__(self, path):
        """Open the log at path and rebuild the index by reading it once."""
        self.path = path
        self.index  = {}
        position = 0
        try:
            with open(self.path,'rb') as rb:
                for line in rb:
                    record = json.loads(line)
                    self.index[record['key']] = position
                    position += len(line)
        except FileNotFoundError:
            pass

    def set(self, key, value):
        """Save a string value under a string key.

        Add one record to the end of the log and point the index at it.
        Earlier lines are never changed.
        """
        with open(self.path,'a') as wb:
            self.index[key] = wb.tell()
            wb.write(json.dumps({'key': key, 'value': value}) + '\n')


    def get(self, key):
        """Return the newest value for key, or None if it was never set.

        Use the index to jump straight to the line, without reading the rest.
        """
        newest = None
        if key in self.index:
            with open(self.path,'r') as rb:
                rb.seek(self.index[key])
                line = rb.readline()
                newest = json.loads(line)['value']
        
        return newest
